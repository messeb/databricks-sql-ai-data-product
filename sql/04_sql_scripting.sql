-- SQL scripting (DBR 16.3+). The whole BEGIN...END block is ONE statement, so it is run as a single
-- statement (src/run_sql.py --single_statement). Fully qualified names are used because there is no USE here.
-- Placeholders __CATALOG__ and __SCHEMA__ are filled in by src/run_sql.py.
BEGIN
  IF EXISTS (SELECT 1 FROM __CATALOG__.__SCHEMA__.customers WHERE churned NOT IN (0, 1)) THEN
    SELECT 'label check failed: churned must be 0 or 1' AS status;
  ELSE
    CREATE OR REPLACE TABLE __CATALOG__.__SCHEMA__.customers_checked AS
    SELECT * FROM __CATALOG__.__SCHEMA__.customers;
    SELECT 'label check passed' AS status;
  END IF;
END
