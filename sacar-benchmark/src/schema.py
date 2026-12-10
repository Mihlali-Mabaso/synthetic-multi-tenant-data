COMMON_COLS = [
    "record_id", "tenant_id", "region", "region_bucket", "age_band",
    "income_band", "product_type", "segment_key", "linkage_key",
    "obs_month", "exposure_months", "account_status", "days_past_due",
    "product_tenor_months", "vintage_cohort", "data_source_system",
]

SB_COLS = COMMON_COLS + [
    "credit_limit_zar", "current_balance_zar", "instalment_zar",
    "overdue_balance_zar", "months_in_arrears", "utilisation_ratio",
    "secured_flag", "ltv_at_origination", "dti_ratio",
    "bureau_enquiries_3m", "delinquency_migration", "restructure_count",
    "cure_count_12m", "term_remaining_months", "written_off_zar",
    "recovery_zar", "interest_rate_pct", "nca_affordability_assessed",
    "balance_at_default_zar",
]

SANTAM_COLS = COMMON_COLS + [
    "sum_insured_zar", "premium_zar", "cover_type", "claim_notified_flag",
    "claim_notified_date", "net_claims_paid_after_recoveries_zar",
    "claims_outstanding_zar", "ibnr_zar", "claims_incurred_zar",
    "loss_ratio", "expense_ratio", "commission_ratio",
    "reinsurance_recovery_zar", "claim_development_month",
    "underwriting_year", "linked_account_id", "declined_flag",
    "exclusion_reason", "policy_lapse_flag",
]

ELEVING_COLS = COMMON_COLS + [
    "market_country", "loan_amount_zar", "outstanding_zar", "instalment_zar",
    "payment_frequency", "disbursement_channel", "asset_type",
    "collateral_value_zar", "depreciation_schedule", "arrears_cycles",
    "write_off_flag", "write_off_amount_zar", "recovery_zar",
    "collection_attempts_30d", "mobile_money_score", "bureau_thin_file_flag",
    "guarantor_flag", "restructure_flag", "cross_border_remittance_flag",
    "outstanding_at_default_zar",
]

REGISTRY_COLS = [
    "ext_id", "region", "age_band", "income_band", "product_hint",
    "household_size", "dwelling_type", "surname_token", "phone_prefix",
    "employer_category", "list_source", "list_vintage",
    "registry_income_precision",
]

DIAGNOSTICS_COLS = ["segment_key", "n", "k_flag_5", "k_flag_12"]