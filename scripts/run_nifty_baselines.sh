#!/usr/bin/env bash
# Run every non-LLM baseline strategy on every Nifty sector setup.
#
# Prerequisite: scripts/download_nifty_data.py must have been run so the
# per-sector pickles and pooled CSV exist under data/india/.

set -euo pipefail

SECTORS=(
    nifty_it
    nifty_bank
    nifty_auto
    nifty_pharma
    nifty_fmcg
    nifty_metal
    nifty_realty
    nifty_energy
    nifty_finserv
    nifty_media
)

STRATEGIES=(
    BuyAndHoldStrategy
    SMACrossStrategy
    WMAStrategy
    BollingerBandsStrategy
    ATRBandStrategy
    TrendFollowingStrategy
    TurnOfTheMonthStrategy
)

DATE_FROM="${DATE_FROM:-2012-01-01}"
DATE_TO="${DATE_TO:-2024-01-01}"
ROLLING_SIZE="${ROLLING_SIZE:-1}"
TRAINING_YEARS="${TRAINING_YEARS:-2}"

for sector in "${SECTORS[@]}"; do
    for strat in "${STRATEGIES[@]}"; do
        echo
        echo "=================================================="
        echo "  Sector: ${sector}   Strategy: ${strat}"
        echo "=================================================="
        python backtest/run_baselines_exp.py \
            --setup "${sector}" \
            --include "${strat}" \
            --date_from "${DATE_FROM}" \
            --date_to "${DATE_TO}" \
            --training_years "${TRAINING_YEARS}" \
            --rolling_window_size "${ROLLING_SIZE}" \
            --rolling_window_step 1 \
            --output_dir backtest/output/india
    done
done

echo
echo "All sector x strategy combos done. Results under backtest/output/india/"
