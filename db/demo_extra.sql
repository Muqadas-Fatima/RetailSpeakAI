-- Extra demo data. Safe to run many times.
-- Run AFTER the main schema is loaded.

INSERT INTO products
  (product_id, store_id, name_en, name_ur, name_roman_ur, aliases,
   category, unit, price, in_stock_qty, low_stock_threshold, max_order_qty, is_active)
VALUES
  ('aaaaaaaa-0000-4000-8000-000000000001',
   '11111111-1111-1111-1111-111111111111',
   'Rooh Afza 800ml', NULL, 'rooh afza',
   'roohafza, rooh afza, sharbat, syrup',
   'Drinks', 'bottle', 650, 2, 5, 10, true)
ON CONFLICT (product_id) DO UPDATE
  SET in_stock_qty = 2, is_active = true;