export type TransferStatus =
  | 'PENDING'
  | 'PAID'
  | 'FAILED'
  | 'CANCELLED'

export interface Customer {
  id: number
  full_name: string
}

export interface Recipient {
  id: number
  customer_id: number
  full_name: string
  country: string
}

export interface Transfer {
  id: number
  customer_id: number
  recipient_id: number
  amount: string
  fee: string
  total: string
  status: TransferStatus
  created_at: string
}

export interface TransferCreate {
  customerId: number
  recipientId: number
  amount: string
}