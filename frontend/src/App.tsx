import { useEffect, useState } from 'react'

import {
  ArrowLeftRight,
  ArrowUpRight,
  CheckCircle2,
  Clock3,
  RefreshCw,
  Wallet,
} from 'lucide-react'

import { api } from './api'

import type {
  Customer,
  Recipient,
  Transfer,
  TransferStatus,
} from './types'


const money = (value: string | number) =>
  new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(Number(value))


const statusStyles: Record<TransferStatus, string> = {
  PENDING: 'bg-amber-100 text-amber-800',
  PAID: 'bg-green-100 text-green-800',
  FAILED: 'bg-red-100 text-red-800',
  CANCELLED: 'bg-slate-100 text-slate-600',
}


function App() {
  const [customers, setCustomers] =
    useState<Customer[]>([])

  const [recipients, setRecipients] =
    useState<Recipient[]>([])

  const [transfers, setTransfers] =
    useState<Transfer[]>([])

  const [customerId, setCustomerId] = useState(0)
  const [recipientId, setRecipientId] = useState(0)

  const [amount, setAmount] = useState('100.00')

  const [filter, setFilter] =
    useState<TransferStatus | ''>('')

  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const [loading, setLoading] = useState(false)
  const [busy, setBusy] = useState(false)

  const [refresh, setRefresh] = useState(0)


  useEffect(() => {
    let active = true

    api.customers()
      .then((data) => {
        if (!active) return

        setCustomers(data)
        setCustomerId(data[0]?.id ?? 0)
      })
      .catch((err: Error) => {
        if (active) setError(err.message)
      })

    return () => {
      active = false
    }
  }, [])


  useEffect(() => {
    if (!customerId) return

    let active = true

    api.recipients(customerId)
      .then((data) => {
        if (!active) return

        setRecipients(data)
        setRecipientId(data[0]?.id ?? 0)
      })
      .catch((err: Error) => {
        if (active) setError(err.message)
      })

    return () => {
      active = false
    }
  }, [customerId])


  useEffect(() => {
    if (!customerId) return

    let active = true

    setLoading(true)

    api.transfers(customerId)
      .then((data) => {
        if (active) setTransfers(data)
      })
      .catch((err: Error) => {
        if (active) setError(err.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [customerId, refresh])


  const validAmount =
    /^\d+(\.\d{1,2})?$/.test(amount) &&
    Number(amount) >= 10 &&
    Number(amount) <= 1000

  const amountCents = validAmount
    ? Math.round(Number(amount) * 100)
    : 0

  const feeCents = validAmount
    ? Math.max(
        Math.floor((amountCents * 3 + 50) / 100),
        200,
      )
    : 0

  const pendingCount = transfers.filter(
    (transfer) => transfer.status === 'PENDING',
  ).length

  const paidTotal = transfers
    .filter((transfer) => transfer.status === 'PAID')
    .reduce(
      (sum, transfer) =>
        sum + Math.round(Number(transfer.amount) * 100),
      0,
    )

  const visibleTransfers = filter
    ? transfers.filter(
        (transfer) => transfer.status === filter,
      )
    : transfers


  async function createTransfer(
    event: React.FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault()

    setError('')
    setSuccess('')

    if (!validAmount) {
      setError(
        'Enter an amount between $10 and $1,000 with at most two decimal places.',
      )
      return
    }

    if (!customerId || !recipientId) {
      setError('Select a customer and recipient.')
      return
    }

    setBusy(true)

    try {
      const transfer = await api.createTransfer({
        customerId,
        recipientId,
        amount,
      })

      setSuccess(
        `Transfer #${transfer.id} created successfully. Total: ${money(transfer.total)}.`,
      )

      setFilter('')
      setRefresh((value) => value + 1)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to create transfer.',
      )
    } finally {
      setBusy(false)
    }
  }


  async function cancelTransfer(id: number) {
    if (!window.confirm(`Cancel transfer #${id}?`)) {
      return
    }

    setBusy(true)
    setError('')
    setSuccess('')

    try {
      await api.cancelTransfer(id)

      setSuccess(`Transfer #${id} cancelled.`)
      setRefresh((value) => value + 1)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to cancel transfer.',
      )
    } finally {
      setBusy(false)
    }
  }


  const inputClass =
    'w-full rounded-xl border border-slate-200 bg-white px-4 py-3 focus:border-green-700'


  return (
    <div className="min-h-screen bg-[#f4f7f5]">

      <header className="bg-[#123b2d] text-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-5">

          <div className="flex items-center gap-3">
            <ArrowLeftRight size={27} />

            <span className="text-2xl font-bold tracking-tight">
              wiremit.
            </span>
          </div>

          <span className="rounded-full bg-white/10 px-3 py-2 text-xs">
            Engineering demo
          </span>

        </div>
      </header>


      <main className="mx-auto max-w-7xl space-y-6 px-5 py-8">

        <section>
          <p className="text-xs font-semibold uppercase tracking-widest text-green-700">
            Transfer management
          </p>

          <h1 className="mt-2 text-3xl font-bold">
            Transfer dashboard
          </h1>

          <p className="mt-2 text-slate-500">
            Create, track and manage your USD transfers.
          </p>
        </section>


        <section className="rounded-2xl border border-slate-200 bg-white p-5">

          <label
            htmlFor="customer"
            className="mb-2 block text-sm font-semibold"
          >
            Active customer
          </label>

          <select
            id="customer"
            className={inputClass}
            value={customerId}
            disabled={busy}
            onChange={(event) => {
              setRecipients([])
              setRecipientId(0)
              setTransfers([])
              setError('')
              setSuccess('')
              setCustomerId(Number(event.target.value))
            }}
          >
            <option value={0} disabled>
              Select customer
            </option>

            {customers.map((customer) => (
              <option
                key={customer.id}
                value={customer.id}
              >
                {customer.full_name}
              </option>
            ))}
          </select>

        </section>


        <section className="grid gap-4 sm:grid-cols-3">

          <Metric
            label="Total transfers"
            value={String(transfers.length)}
            icon={<ArrowLeftRight />}
          />

          <Metric
            label="Paid amount"
            value={money(paidTotal / 100)}
            icon={<Wallet />}
          />

          <Metric
            label="Pending transfers"
            value={String(pendingCount)}
            icon={<Clock3 />}
          />

        </section>


        {error && (
          <div
            role="alert"
            className="rounded-xl border border-red-200 bg-red-50 p-4 text-red-800"
          >
            {error}
          </div>
        )}

        {success && (
          <div
            role="status"
            className="flex items-center gap-3 rounded-xl border border-green-200 bg-green-50 p-4 text-green-800"
          >
            <CheckCircle2 size={20} />
            {success}
          </div>
        )}


        <div className="grid items-start gap-6 lg:grid-cols-[360px_1fr]">

          <section className="rounded-2xl border border-slate-200 bg-white p-6">

            <h2 className="text-xl font-bold">
              New transfer
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              Send money to a saved recipient.
            </p>

            <form
              onSubmit={createTransfer}
              className="mt-6 space-y-5"
            >

              <div>
                <label
                  htmlFor="recipient"
                  className="mb-2 block text-sm font-semibold"
                >
                  Recipient
                </label>

                <select
                  id="recipient"
                  className={inputClass}
                  value={recipientId}
                  disabled={busy}
                  onChange={(event) =>
                    setRecipientId(
                      Number(event.target.value),
                    )
                  }
                  required
                >
                  <option value={0} disabled>
                    Select recipient
                  </option>

                  {recipients.map((recipient) => (
                    <option
                      key={recipient.id}
                      value={recipient.id}
                    >
                      {recipient.full_name} — {recipient.country}
                    </option>
                  ))}
                </select>
              </div>


              <div>
                <label
                  htmlFor="amount"
                  className="mb-2 block text-sm font-semibold"
                >
                  Amount (USD)
                </label>

                <input
                  id="amount"
                  type="text"
                  inputMode="decimal"
                  value={amount}
                  onChange={(event) =>
                    setAmount(event.target.value)
                  }
                  className={inputClass}
                  placeholder="100.00"
                  required
                />

                <p className="mt-2 text-xs text-slate-500">
                  Minimum $10 · Maximum $1,000
                </p>
              </div>


              <div className="space-y-3 rounded-xl bg-[#f4f7f5] p-4">

                <div className="flex justify-between text-sm">
                  <span>Transfer amount</span>
                  <strong>{money(amountCents / 100)}</strong>
                </div>

                <div className="flex justify-between text-sm">
                  <span>Estimated fee</span>
                  <strong>{money(feeCents / 100)}</strong>
                </div>

                <div className="border-t border-slate-200 pt-3">

                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold">
                      Estimated total
                    </span>

                    <strong className="text-2xl text-green-800">
                      {money(
                        (amountCents + feeCents) / 100,
                      )}
                    </strong>
                  </div>

                </div>

                <p className="text-xs text-slate-500">
                  Fee: 3%, with a minimum of $2.
                </p>

              </div>


              <button
                type="submit"
                disabled={
                  busy || !customerId || !recipientId
                }
                className="w-full rounded-xl bg-[#166534] px-4 py-3 font-semibold text-white hover:bg-green-800 disabled:opacity-50"
              >
                {busy ? 'Processing...' : 'Create transfer'}
              </button>

            </form>

          </section>


          <section className="min-w-0 rounded-2xl border border-slate-200 bg-white p-6">

            <div className="flex flex-wrap items-center justify-between gap-3">

              <h2 className="text-xl font-bold">
                Transfer history
              </h2>

              <button
                type="button"
                aria-label="Refresh transfers"
                disabled={busy || loading}
                onClick={() =>
                  setRefresh((value) => value + 1)
                }
                className="rounded-lg border border-slate-200 p-2 hover:bg-slate-50"
              >
                <RefreshCw size={18} />
              </button>

            </div>


            <select
              aria-label="Filter by status"
              value={filter}
              onChange={(event) =>
                setFilter(
                  event.target.value as TransferStatus | '',
                )
              }
              className={`${inputClass} my-5`}
            >
              <option value="">All statuses</option>
              <option value="PENDING">Pending</option>
              <option value="PAID">Paid</option>
              <option value="FAILED">Failed</option>
              <option value="CANCELLED">Cancelled</option>
            </select>


            {loading ? (
              <p className="py-10 text-center text-slate-500">
                Loading transfers...
              </p>
            ) : visibleTransfers.length === 0 ? (
              <p className="py-10 text-center text-slate-500">
                No transfers found.
              </p>
            ) : (

              <div className="overflow-x-auto">

                <table className="w-full whitespace-nowrap text-left text-sm">

                  <thead className="border-b border-slate-200 text-xs uppercase text-slate-500">

                    <tr>
                      <th className="py-3 pr-4">Transfer</th>
                      <th className="py-3 pr-4">Amount</th>
                      <th className="py-3 pr-4">Fee</th>
                      <th className="py-3 pr-4">Status</th>
                      <th className="py-3">Action</th>
                    </tr>

                  </thead>

                  <tbody>

                    {visibleTransfers.map((transfer) => (

                      <tr
                        key={transfer.id}
                        className="border-b border-slate-100"
                      >

                        <td className="py-4 pr-4">

                          <div className="flex items-center gap-2">
                            <ArrowUpRight
                              size={16}
                              className="text-green-700"
                            />

                            <strong>#{transfer.id}</strong>
                          </div>

                          <p className="mt-1 text-xs text-slate-500">
                            {new Date(
                              transfer.created_at,
                            ).toLocaleDateString('en-GB')}
                          </p>

                        </td>

                        <td className="py-4 pr-4 font-semibold">
                          {money(transfer.amount)}
                        </td>

                        <td className="py-4 pr-4">
                          {money(transfer.fee)}
                        </td>

                        <td className="py-4 pr-4">

                          <span
                            className={`rounded-full px-3 py-1 text-xs font-semibold ${statusStyles[transfer.status]}`}
                          >
                            {transfer.status}
                          </span>

                        </td>

                        <td className="py-4">

                          {transfer.status === 'PENDING' ? (
                            <button
                              disabled={busy}
                              onClick={() =>
                                cancelTransfer(transfer.id)
                              }
                              className="text-sm font-semibold text-red-700 hover:underline disabled:opacity-50"
                            >
                              Cancel
                            </button>
                          ) : (
                            <span className="text-slate-400">
                              —
                            </span>
                          )}

                        </td>

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>

            )}

          </section>

        </div>


        <footer className="border-t border-slate-200 py-5 text-center text-xs text-slate-500">
          Wiremit Transfer Service · Engineering assessment ·
          Synthetic data only · No real money is transferred.
        </footer>

      </main>

    </div>
  )
}


function Metric({
  label,
  value,
  icon,
}: {
  label: string
  value: string
  icon: React.ReactNode
}) {
  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5">

      <div className="flex items-center justify-between">

        <p className="text-sm text-slate-500">
          {label}
        </p>

        <div className="rounded-xl bg-green-50 p-3 text-green-700">
          {icon}
        </div>

      </div>

      <p className="mt-3 text-3xl font-bold tracking-tight">
        {value}
      </p>

    </article>
  )
}


export default App