-- Initial Shop Settings and Service Categories Seed for Nanu Mobile Repairing

INSERT INTO shop_settings (
    id,
    shop_name,
    phone,
    email,
    address,
    timezone,
    currency,
    opening_hours,
    settings
)
SELECT
    '00000000-0000-0000-0000-000000000001',
    'Nanu Mobile Repairing',
    '088080 90800',
    NULL,
    '98/A, Charari, Lal Bangla, J K Puri, Kanpur, Uttar Pradesh 208007',
    'Asia/Kolkata',
    'INR',
    '{"tue_sun": "11:00 AM - 10:00 PM", "mon": "Closed", "maps_url": "https://share.google/OaA2k565ipGaid1M7"}'::jsonb,
    '{"recycle_bin_retention_days": 30}'::jsonb
WHERE NOT EXISTS (SELECT 1 FROM shop_settings);

INSERT INTO service_categories (service_name, description, is_active) VALUES
    ('Display replacement', 'Full LCD/OLED display assembly replacement.', TRUE),
    ('Touchscreen replacement', 'Digitizer / touch glass repair.', TRUE),
    ('Battery replacement', 'New battery installation and testing.', TRUE),
    ('Charging port repair', 'USB-C / Lightning / Micro-USB port repair or replacement.', TRUE),
    ('Speaker and microphone repair', 'Earpiece, loudspeaker, or mic replacement.', TRUE),
    ('Camera repair', 'Front/rear camera module or lens repair.', TRUE),
    ('Motherboard repair', 'IC, power rail, and logic board micro-soldering.', TRUE),
    ('Software troubleshooting', 'OS flashing, bootloop recovery, and software repair.', TRUE),
    ('Network-related repair', 'SIM slot, antenna, Wi-Fi, or baseband repair.', TRUE),
    ('Water damage diagnosis', 'Ultrasonic cleaning and liquid damage inspection.', TRUE),
    ('Back panel replacement', 'Rear glass or back housing replacement.', TRUE),
    ('Button replacement', 'Power, volume, or side key repair.', TRUE),
    ('General diagnosis', 'Comprehensive device inspection and fault identification.', TRUE),
    ('Other services', 'Custom or miscellaneous mobile repair work.', TRUE)
ON CONFLICT (service_name) DO NOTHING;
