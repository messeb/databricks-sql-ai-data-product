# ai_forecast

Table-valued function that extends a time series into the future. It is a predictive AI function, not an LLM call.

## On Databricks (preview)

```sql
CREATE OR REPLACE TABLE ticket_volume_forecast AS
SELECT *
FROM AI_FORECAST(
  TABLE(ticket_volume_daily),
  horizon => '2026-12-31',
  time_col => 'ds',
  value_col => 'tickets',
  version => '2'
);
```

- Signature (simplified, v2): `ai_forecast(observed, horizon, time_col, value_col [, group_col] [, covariate_col] [, prediction_interval_width] [, frequency] [, holiday_region] [, positive_only] [, version])`.
- `observed` needs one DATE or TIMESTAMP column and one or more numeric value columns.
- Output: the time column, then `{value}_forecast`, `{value}_upper` and `{value}_lower` (DOUBLE).
- Requirements from the docs: a Pro or Serverless SQL warehouse. Version 2 is recommended, but needs the *AI Forecast V2* preview enabled by a workspace admin on the Previews page. Version 1 is the default today.
- The job runs this as `ai_forecast_optional`, so a missing preview logs a warning and does not fail the job.

## Locally (DuckDB)

`local/sql/05_linear_forecast.sql` fits a linear trend with `regr_slope` and `regr_intercept`. It produces the same input and output shape, but it is not the Databricks model. Use it to see the pipeline, not to forecast.

## Tips

- Forecast on complete days. A missing day looks like zero tickets and skews the trend.
- The horizon is exclusive at the end. Check the last date in the output.
- Keep the prediction interval in the output. A point forecast without it hides the uncertainty.

## Status

- The Databricks syntax follows the official `ai_forecast` page. This repo did not run it, because the preview was not enabled.

See also: [ai_query](ai_query.md).
