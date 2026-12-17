CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE IF NOT EXISTS rooms (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    room_number VARCHAR(10) NOT NULL UNIQUE,
    room_type VARCHAR(50) NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    price_per_night NUMERIC(10, 2) NOT NULL CHECK (price_per_night > 0)
);

CREATE TABLE IF NOT EXISTS reservations (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    room_id BIGINT NOT NULL REFERENCES rooms(id),
    guest_name VARCHAR(120) NOT NULL,
    guest_email VARCHAR(150) NOT NULL,
    guest_count INTEGER NOT NULL CHECK (guest_count > 0),
    check_in DATE NOT NULL,
    check_out DATE NOT NULL,
    total_price NUMERIC(10, 2) NOT NULL CHECK (total_price > 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (check_out > check_in),

    CONSTRAINT no_overlapping_reservations
        EXCLUDE USING gist (
            room_id WITH =,
            (daterange(check_in, check_out, '[)')) WITH &&
        )
);

INSERT INTO rooms (room_number, room_type, capacity, price_per_night)
VALUES
    ('101', 'Individual', 1, 100.00),
    ('102', 'Matrimonial', 2, 150.00),
    ('201', 'Doble', 2, 180.00),
    ('202', 'Familiar', 4, 250.00)
ON CONFLICT (room_number) DO NOTHING;

ALTER TABLE reservations
ADD COLUMN IF NOT EXISTS confirmation_code UUID
NOT NULL DEFAULT gen_random_uuid();

CREATE UNIQUE INDEX IF NOT EXISTS reservations_confirmation_idx
ON reservations (confirmation_code);