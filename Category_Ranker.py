import pandas as pd


def rank_niches(file_name, output_file):
    df = pd.read_excel(file_name, sheet_name=None)
    writer = pd.ExcelWriter(f"{output_file}.xlsx")

    for sheet_name, df_cat in df.items():
        # Derived parameters
        df_cat['Demand Stability Ratio'] = df_cat['Search Volume (past 90 days)']/(df_cat['Search Volume (past 360 days)']/4)
        df_cat['Search Growth 90'] = df_cat['Search Volume Growth (past 90 days)']*100
        df_cat['Search Growth 180'] = df_cat['Search Volume Growth (Past 180 days)']*100
        df_cat['Units sold 360'] = (df_cat['Units Sold Upper Bound (Past 360 days)'] + df_cat['Units Sold Lower Bound (Past 360 days)'])/2
        df_cat['Units Per Seller'] = ((df_cat['Units Sold Lower Bound (Past 360 days)'] +
            df_cat['Units Sold Upper Bound (Past 360 days)'])/2)/df_cat['Number of Top Clicked Products']
        df_cat['Sales Spread'] = df_cat['Units Sold Upper Bound (Past 360 days)']/df_cat['Units Sold Lower Bound (Past 360 days)']
        df_cat['Pricing Power'] = df_cat['Maximum Price (past 360 days) (INR)']/df_cat['Minimum Price (past 360 days) (INR)']
        df_cat['Return Rate'] = df_cat['Return Rate (Past 360 days)'] * 100

        # Percentile calculation
        df_cat['Demand_Pctl'] = df_cat['Units sold 360'].rank(pct=True)
        df_cat['UnitsPerSeller_Pctl'] = df_cat['Units Per Seller'].rank(pct=True)
        df_cat['Return_Pctl'] = df_cat['Return Rate'].rank(pct=True)
        df_cat['Return_Pctl_Inverted'] = 1 - df_cat['Return_Pctl']
        df_cat['Growth90_Pctl'] = df_cat['Search Growth 90'].rank(pct=True)
        df_cat['Growth180_Pctl'] = df_cat['Search Growth 180'].rank(pct=True)
        df_cat['Stability_Pctl'] = df_cat['Demand Stability Ratio'].rank(pct=True)
        df_cat['Pricing_Pctl'] = df_cat['Pricing Power'].rank(pct=True)
        df_cat['Spread_Pctl'] = df_cat['Sales Spread'].rank(pct=True)
        
        # Score calculation
        df_cat['Composite_Score'] = (
            0.30 * df_cat['Demand_Pctl'] +
            0.25 * df_cat['UnitsPerSeller_Pctl'] +
            0.20 * df_cat['Return_Pctl_Inverted'] +
            0.15 * df_cat[['Growth90_Pctl','Growth180_Pctl']].max(axis=1) +
            0.10 * df_cat['Stability_Pctl']
        )

        # Filters
        growth_rate_filter = (df_cat['Search Volume Growth (Past 180 days)'] > 0.0) & \
        (df_cat['Search Volume Growth (past 90 days)'] > 0.0)

        demand_filter = df_cat['Demand_Pctl'] >= 0.6
        competition_filter = df_cat['UnitsPerSeller_Pctl'] >= 0.6
        return_filter = df_cat['Return_Pctl_Inverted'] >= 0.6
        growth_filter = (
            (df_cat['Growth90_Pctl'] >= 0.5) |
            (df_cat['Growth180_Pctl'] >= 0.5)
        )
        stability_filter = df_cat['Stability_Pctl'] >= 0.4
        pricing_filter = df_cat['Pricing_Pctl'] >= 0.4

        filtered_df = df_cat[
            # growth_rate_filter &
            demand_filter &
            competition_filter &
            return_filter &
            growth_filter &
            stability_filter &
            pricing_filter
        ]

        filtered_df.sort_values(by='Composite_Score', ascending=False, inplace=True)

        filtered_df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    writer.close()


if __name__ == '__main__':
    output_file = input("Enter output file name: ")
    rank_niches('dataset/Niche Hunt Raw.xlsx', output_file)