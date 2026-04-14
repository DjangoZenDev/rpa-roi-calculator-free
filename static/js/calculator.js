/**
 * RPA ROI Calculator — Live Calculation (Alpine.js component)
 * Free Version
 */

function roiCalculator() {
    return {
        // Inputs bound to form fields via x-model
        manual_time: 0,
        transactions: 0,
        hourly_rate: 0,
        dev_cost: 0,
        maintenance: 0,
        error_reduction: 0,
        time_saved: 0,

        // Computed results
        results: {
            monthly_time_saved_hours: 0,
            monthly_cost_savings: 0,
            annual_cost_savings: 0,
            annual_roi: 0,
            payback_period_months: 0,
            break_even_month: 0,
        },

        init() {
            const fields = [
                'manual_time', 'transactions', 'hourly_rate', 'dev_cost',
                'maintenance', 'error_reduction', 'time_saved'
            ];
            fields.forEach(f => this.$watch(f, () => this.calculate()));
        },

        calculate() {
            const manualTime = parseFloat(this.manual_time) || 0;
            const transactions = parseInt(this.transactions) || 0;
            const hourlyRate = parseFloat(this.hourly_rate) || 0;
            const devCost = parseFloat(this.dev_cost) || 0;
            const maintenanceCost = parseFloat(this.maintenance) || 0;
            const errorReduction = parseFloat(this.error_reduction) || 0;
            const timeSavedPct = parseFloat(this.time_saved) || 0;

            const minutesSavedPerTxn = manualTime * (timeSavedPct / 100);
            const totalMinutesSaved = minutesSavedPerTxn * transactions;
            const monthlyTimeSavedHours = totalMinutesSaved / 60;

            const monthlyLaborSavings = monthlyTimeSavedHours * hourlyRate;
            const errorBonus = monthlyLaborSavings * (errorReduction / 100);
            const monthlyGrossSavings = monthlyLaborSavings + errorBonus;
            const monthlyCostSavings = monthlyGrossSavings - maintenanceCost;

            const annualCostSavings = monthlyCostSavings * 12;

            let annualRoi = 0;
            if (devCost > 0) {
                annualRoi = ((annualCostSavings - devCost) / devCost) * 100;
            } else if (annualCostSavings > 0) {
                annualRoi = 9999.99;
            }

            let paybackPeriod = 0;
            if (monthlyCostSavings > 0) {
                paybackPeriod = devCost / monthlyCostSavings;
            }

            const breakEvenMonth = monthlyCostSavings > 0 ? Math.ceil(paybackPeriod) : 0;

            this.results = {
                monthly_time_saved_hours: monthlyTimeSavedHours,
                monthly_cost_savings: monthlyCostSavings,
                annual_cost_savings: annualCostSavings,
                annual_roi: annualRoi,
                payback_period_months: paybackPeriod,
                break_even_month: breakEvenMonth,
            };
        },

        formatCurrency(value) {
            const num = parseFloat(value) || 0;
            return '\u20ac' + num.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        },

        formatPercent(value) {
            const num = parseFloat(value) || 0;
            return num.toFixed(1) + '%';
        },
    };
}
