
-- Query A:
-- List PENDING transfers older than one hour,
-- including customer and recipient names.

SELECT
    t.id AS transfer_id,
    c.full_name AS customer_name,
    r.full_name AS recipient_name,
    t.amount,
    t.fee,
    t.total,
    t.status,
    t.created_at
FROM transfers AS t
INNER JOIN customers AS c
    ON t.customer_id = c.id
INNER JOIN recipients AS r
    ON t.recipient_id = r.id
WHERE t.status = 'PENDING'
    AND t.created_at < CURRENT_TIMESTAMP - INTERVAL '1 hour'
ORDER BY t.created_at ASC;


-- Query B:
-- Total transfer amounts and fees per customer
-- for the current calendar month, highest amount first.
-- Includes all statuses and customers with zero transfers.

SELECT
    c.id AS customer_id,
    c.full_name AS customer_name,
    COALESCE(SUM(t.amount), 0.00) AS total_amount,
    COALESCE(SUM(t.fee), 0.00) AS total_fees
FROM customers AS c
LEFT JOIN transfers AS t
    ON c.id = t.customer_id
    AND t.created_at >= DATE_TRUNC(
        'month', CURRENT_TIMESTAMP
    )
    AND t.created_at < DATE_TRUNC(
        'month', CURRENT_TIMESTAMP
    ) + INTERVAL '1 month'
GROUP BY c.id, c.full_name
ORDER BY total_amount DESC, c.id ASC;


-- Query C:
-- List customers who have never made a transfer.

SELECT
    c.id AS customer_id,
    c.full_name AS customer_name,
    c.email
FROM customers AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM transfers AS t
    WHERE t.customer_id = c.id
)
ORDER BY c.id;
