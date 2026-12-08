import type {
  Customer,
  Recipient,
  Transfer,
  TransferCreate,
  TransferStatus,
} from './types'

const API_BASE = '/api'

async function request<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {
  const response = await fetch(
    `${API_BASE}${path}`,
    options,
  )

  if (!response.ok) {
    const error = await response
      .json()
      .catch(() => ({}))

    const message = Array.isArray(error.errors)
      ? error.errors
          .map(
            (item: { message: string }) =>
              item.message,
          )
          .join('; ')
      : error.detail

    throw new Error(
      message || `Request failed (${response.status})`,
    )
  }

  return response.json() as Promise<T>
}

export const api = {
  health: () =>
    request<{ status: string }>('/health'),

  customers: () =>
    request<Customer[]>('/customers'),

  recipients: (customerId: number) =>
    request<Recipient[]>(
      `/customers/${customerId}/recipients`,
    ),

  transfers: (
    customerId: number,
    status?: TransferStatus,
  ) =>
    request<Transfer[]>(
      `/customers/${customerId}/transfers` +
        (status ? `?status=${status}` : ''),
    ),

  createTransfer: (data: TransferCreate) =>
    request<Transfer>('/transfers', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    }),

  cancelTransfer: (id: number) =>
    request<Transfer>(
      `/transfers/${id}/cancel`,
      {
        method: 'PATCH',
      },
    ),
}