# AI Analysis Pipeline

## Upload-to-Insight Pipeline

When a dataset is uploaded, processing runs as a state machine:

1. `uploaded`
2. `validated`
3. `cleaned`
4. `profiled`
5. `analyzed`
6. `insights_generated`
7. `completed`

Failure in any step marks dataset status `failed` with structured error metadata.

## Detailed Steps

### 1. Validate Dataset
- Extension whitelist: `.csv`, `.xlsx`, `.xls`
- MIME sniffing and size checks
- Header normalization and duplicate column detection
- Reject encrypted or malformed spreadsheets

### 2. Clean Missing Values
- Infer semantic column types first
- Numeric: impute with median (configurable)
- Categorical: impute with mode or explicit `Unknown`
- Datetime: parse and normalize timezone
- Preserve cleaning decisions in metadata for explainability

### 3. Detect Column Types
- Primitive types: numeric, categorical, datetime, boolean, text
- Semantic tags: id, measure, dimension, currency, percentage
- Store inferred schema and confidence scores

### 4. Generate Statistical Profile
- Row/column counts
- Null %, unique %, cardinality
- Numeric summary: min, max, mean, median, std, quantiles
- Categorical top values and frequency distribution

### 5. Detect Correlations
- Numeric Pearson/Spearman correlation matrix
- Ranked strongest positive/negative relationships
- Filter by significance threshold to avoid noise

### 6. Identify Anomalies
- IQR and Z-score baseline rules
- IsolationForest for multivariate anomaly scoring
- Track anomaly ratio and affected segments

### 7. Generate Visualizations
- Time series trend charts for datetime + metric combinations
- Category contribution bar/pie charts
- Correlation heatmap for numeric columns
- Save chart specs (JSON) for frontend rendering

### 8. Run AI Insight Generation
Input payload includes:
- dataset metadata (rows, columns, schema)
- profile stats
- anomalies and correlations
- trend summaries
- plan tier and token budget

LLM output contract:
- key insights
- opportunities
- warnings
- recommendations
- confidence rationale

## Chat With Data Pipeline

1. User question received
2. Query planner creates constrained analysis plan (no raw arbitrary code)
3. Plan converted to safe operations in DuckDB/Pandas adapter
4. Execution results serialized (tabular + aggregates)
5. LLM produces final explanation with evidence

Guardrails:
- No filesystem/network operations in query execution layer
- Max runtime, max rows, and memory caps
- Allowed operations whitelist
