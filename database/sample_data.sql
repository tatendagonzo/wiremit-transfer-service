
-- Synthetic demonstration data only.
-- No real customer information is used.

BEGIN;

INSERT INTO customers (full_name, email)
VALUES
    ('Demo Customer A', 'customer.a@example.com'),
    ('Demo Customer B', 'customer.b@example.com'),
    ('Demo Customer C', 'customer.c@example.com');

INSERT INTO recipients (customer_id, full_name, country)
VALUES
    (1, 'Demo Recipient A', 'Zimbabwe'),
    (1, 'Demo Recipient B', 'South Africa'),
    (2, 'Demo Recipient C', 'Zambia'),
    (3, 'Demo Recipient D', 'Botswana');

INSERT INTO transfers (
    customer_id,
    recipient_id,
    amount,
    fee,
    total,
    status,
    created_at
)
VALUES
    (1, 1, 100.00, 3.00, 103.00, 'PAID',
        CURRENT_TIMESTAMP),

    (1, 2, 50.00, 2.00, 52.00, 'PENDING',
        CURRENT_TIMESTAMP - INTERVAL '2 hours'),

    (1, 1, 200.00, 6.00, 206.00, 'PAID',
        CURRENT_TIMESTAMP),

    (1, 2, 10.00, 2.00, 12.00, 'FAILED',
        CURRENT_TIMESTAMP - INTERVAL '3 days'),

    (1, 1, 500.00, 15.00, 515.00, 'CANCELLED',
        CURRENT_TIMESTAMP - INTERVAL '1 month'),

    (2, 3, 75.00, 2.25, 77.25, 'PENDING',
        CURRENT_TIMESTAMP - INTERVAL '30 minutes'),

    (2, 3, 150.00, 4.50, 154.50, 'PAID',
        CURRENT_TIMESTAMP),

    (2, 3, 1000.00, 30.00, 1030.00, 'PAID',
        CURRENT_TIMESTAMP - INTERVAL '4 days'),

    (2, 3, 66.67, 2.00, 68.67, 'FAILED',
        CURRENT_TIMESTAMP - INTERVAL '5 days'),

    (2, 3, 300.00, 9.00, 309.00, 'PENDING',
        CURRENT_TIMESTAMP - INTERVAL '3 hours');

COMMIT;
