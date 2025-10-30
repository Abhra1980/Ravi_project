import pandas as pd
import sys
sys.path.append('.')
from simple_excel_viewer import create_utilization_analysis, load_and_process_data

def test_utilization_calculation():
    """Test the updated utilization calculation logic"""
    print("Testing Updated Utilization Calculation Logic")
    print("=" * 50)
    
    # Load data
    df = load_and_process_data("default")
    
    if df is not None:
        print(f"Data loaded successfully: {len(df)} rows")
        print(f"Columns available: {df.columns.tolist()}")
        print()
        
        # Show sample data structure
        print("Sample of data structure:")
        sample_df = df[['User', 'Month', 'Type', 'Total']].head(10)
        print(sample_df)
        print()
        
        # Test the logic manually for one user
        sample_user = df['User'].iloc[0]
        sample_month = df['Month'].iloc[0]
        
        print(f"Testing calculation for User: {sample_user}, Month: {sample_month}")
        print("-" * 40)
        
        # Filter data for this user and month
        user_month_data = df[(df['User'] == sample_user) & (df['Month'] == sample_month)]
        
        # Calculate Logged Hours (sum of Total for all Type options)
        total_logged_hours = user_month_data['Total'].sum()
        print(f"Total Logged Hours (sum of 'Total' for all types): {total_logged_hours}")
        
        # Calculate Billable Hours (sum of Total for Billable type only)
        billable_data = user_month_data[user_month_data['Type'] == 'Billable']
        billable_hours = billable_data['Total'].sum()
        print(f"Billable Hours (sum of 'Total' for Billable type only): {billable_hours}")
        
        # Calculate Utilization %
        if total_logged_hours > 0:
            utilization_percent = (billable_hours / total_logged_hours) * 100
            print(f"Utilization %: {utilization_percent:.2f}%")
        else:
            print("Utilization %: 0.00% (no logged hours)")
        
        print()
        print("Type breakdown for this user/month:")
        type_breakdown = user_month_data.groupby('Type')['Total'].sum()
        for type_name, hours in type_breakdown.items():
            print(f"  {type_name}: {hours} hours")
        
        print("\n" + "=" * 50)
        print("Running create_utilization_analysis function...")
        
        # Test the function
        utilization_df = create_utilization_analysis(df)
        
        if utilization_df is not None:
            print(f"Utilization analysis created successfully: {len(utilization_df)} rows")
            print("\nFirst few rows of utilization analysis:")
            print(utilization_df.head())
            
            # Find our test user/month in the results
            test_row = utilization_df[(utilization_df['User'] == sample_user) & (utilization_df['Month'] == sample_month)]
            if not test_row.empty:
                print(f"\nVerification for {sample_user} in {sample_month}:")
                print(f"Function result - Total Logged Hours: {test_row['Total Logged Hours'].iloc[0]}")
                print(f"Function result - Billable Hours: {test_row['Billable Hours'].iloc[0]}")
                print(f"Function result - Utilization %: {test_row['Utilization %'].iloc[0]}%")
                
                # Verify calculations match
                if (abs(test_row['Total Logged Hours'].iloc[0] - total_logged_hours) < 0.01 and
                    abs(test_row['Billable Hours'].iloc[0] - billable_hours) < 0.01):
                    print("✅ Calculations match! The function is working correctly.")
                else:
                    print("❌ Calculations don't match. Check the function logic.")
        else:
            print("❌ Function returned None. Check for errors.")
    else:
        print("❌ Failed to load data")

if __name__ == "__main__":
    test_utilization_calculation()