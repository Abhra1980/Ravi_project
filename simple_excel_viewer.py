import streamlit as st
import pandas as pd
import os
import plotly.express as px
import plotly.graph_objects as go

# Set page configuration
st.set_page_config(
    page_title="AS/IS Billable Resources Dashboard",
    page_icon="🏠",
    layout="wide"
)

# Sidebar for page navigation
st.sidebar.title("📊 Navigation")
page = st.sidebar.selectbox(
    "Select Page:",
    ["📊 Data View", "📈 Billable/Non-Billable Analysis", "💳 Billing Type Analysis", "🔖 Billable Type", "📂 Category Analysis", "👨‍💼 Manager Analysis"]
)

# App title with styling
st.markdown("""
<div style="background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px;">
    <h1 style="color: white; text-align: center; margin: 0; font-size: 2.5rem;">
        🏠 AS/IS Billable Resources Dashboard
    </h1>
    <p style="color: white; text-align: center; margin: 10px 0 0 0; font-size: 1.1rem; opacity: 0.9;">
        Professional Time Tracking & Utilization Analysis for Offshore Teams
    </p>
</div>
""", unsafe_allow_html=True)

# Function to create cascading filters
def create_cascading_filters(df, key_suffix=""):
    """Create cascading filters where each filter affects subsequent filter options"""
    if df is None or df.empty:
        return df
    
    # Initialize with full dataset - make a complete copy
    original_df = df.copy()
    current_filtered_df = df.copy()
    
    # Create Year and Month fields for filtering if not exist
    if 'Week starts on' in original_df.columns:
        try:
            # Convert to datetime if not already
            original_df['Week starts on'] = pd.to_datetime(original_df['Week starts on'], errors='coerce')
            current_filtered_df['Week starts on'] = original_df['Week starts on']
            
            # Create Year field if not exists
            if 'Year' not in original_df.columns:
                original_df['Year'] = original_df['Week starts on'].dt.year
                current_filtered_df['Year'] = original_df['Year']
            
            # Create Month field if not exists
            if 'Month' not in original_df.columns:
                original_df['Month'] = original_df['Week starts on'].dt.strftime('%B')
                current_filtered_df['Month'] = original_df['Month']
        except Exception:
            pass
    
    st.sidebar.markdown("---")
    st.sidebar.header("🔍 Cascading Filters")
    
    # 1. Filter by Year (first level)
    if 'Year' in current_filtered_df.columns:
        st.sidebar.subheader("📅 Filter by Year:")
        available_years = sorted(current_filtered_df['Year'].dropna().unique().tolist())
        
        all_years = st.sidebar.checkbox("All Years ✕", value=True, key=f"all_years{key_suffix}")
        if not all_years:
            selected_years = st.sidebar.multiselect(
                "Select specific years:", 
                available_years, 
                default=available_years if available_years else [], 
                key=f"year_filter{key_suffix}"
            )
            # Apply year filter for cascading
            if selected_years:
                current_filtered_df = current_filtered_df[current_filtered_df['Year'].isin(selected_years)]
    
    # 2. Filter by Month (second level - cascaded from Year)
    if 'Month' in current_filtered_df.columns:
        st.sidebar.subheader("📅 Filter by Month:")
        available_months = sorted(current_filtered_df['Month'].dropna().unique().tolist())
        
        all_months = st.sidebar.checkbox("All Months ✕", value=True, key=f"all_months{key_suffix}")
        if not all_months:
            selected_months = st.sidebar.multiselect(
                "Select specific months:", 
                available_months, 
                default=available_months if available_months else [], 
                key=f"month_filter{key_suffix}"
            )
            # Apply month filter for cascading
            if selected_months:
                current_filtered_df = current_filtered_df[current_filtered_df['Month'].isin(selected_months)]
    
    # 3. Filter by Week Number (third level - cascaded from Year + Month)
    if 'Week Number' in current_filtered_df.columns:
        st.sidebar.subheader("📊 Filter by Week Number:")
        available_weeks = sorted(current_filtered_df['Week Number'].dropna().unique().tolist())
        
        all_weeks = st.sidebar.checkbox("All Weeks ✕", value=True, key=f"all_weeks{key_suffix}")
        if not all_weeks:
            selected_weeks = st.sidebar.multiselect(
                "Select specific weeks:", 
                available_weeks, 
                default=available_weeks if available_weeks else [], 
                key=f"week_filter{key_suffix}"
            )
            # Apply week filter for cascading
            if selected_weeks:
                current_filtered_df = current_filtered_df[current_filtered_df['Week Number'].isin(selected_weeks)]
    
    # 4. Filter by User (fourth level - cascaded from previous filters)
    if 'User' in current_filtered_df.columns:
        st.sidebar.subheader("👤 Filter by User:")
        available_users = sorted(current_filtered_df['User'].dropna().unique().tolist())
        
        all_users = st.sidebar.checkbox("All Users ✕", value=True, key=f"all_users{key_suffix}")
        if not all_users:
            selected_users = st.sidebar.multiselect(
                "Select specific users:", 
                available_users, 
                default=available_users if available_users else [], 
                key=f"user_filter{key_suffix}"
            )
            # Apply user filter for cascading
            if selected_users:
                current_filtered_df = current_filtered_df[current_filtered_df['User'].isin(selected_users)]
    
    # 5. Filter by Type (fifth level - cascaded from all previous filters)
    if 'Type' in current_filtered_df.columns:
        st.sidebar.subheader("🏷️ Filter by Type:")
        available_types = sorted(current_filtered_df['Type'].dropna().unique().tolist())
        
        all_types = st.sidebar.checkbox("All Types ✕", value=True, key=f"all_types{key_suffix}")
        if not all_types:
            selected_types = st.sidebar.multiselect(
                "Select specific types:", 
                available_types, 
                default=available_types if available_types else [], 
                key=f"type_filter{key_suffix}"
            )
            # Apply type filter for cascading
            if selected_types:
                current_filtered_df = current_filtered_df[current_filtered_df['Type'].isin(selected_types)]
    
    # 6. Filter by Billing Type (sixth level)
    if 'Billing type' in current_filtered_df.columns:
        st.sidebar.subheader("💰 Filter by Billing Type:")
        available_billing_types = sorted(current_filtered_df['Billing type'].dropna().unique().tolist())
        
        all_billing_types = st.sidebar.checkbox("All Billing Types ✕", value=True, key=f"all_billing_types{key_suffix}")
        if not all_billing_types:
            selected_billing_types = st.sidebar.multiselect(
                "Select specific billing types:", 
                available_billing_types, 
                default=available_billing_types if available_billing_types else [], 
                key=f"billing_type_filter{key_suffix}"
            )
            # Apply billing type filter for cascading
            if selected_billing_types:
                current_filtered_df = current_filtered_df[current_filtered_df['Billing type'].isin(selected_billing_types)]
    
    # 7. Filter by Category (seventh level)
    if 'Category' in current_filtered_df.columns:
        st.sidebar.subheader("📂 Filter by Category:")
        available_categories = sorted(current_filtered_df['Category'].dropna().unique().tolist())
        
        all_categories = st.sidebar.checkbox("All Categories ✕", value=True, key=f"all_categories{key_suffix}")
        if not all_categories:
            selected_categories = st.sidebar.multiselect(
                "Select specific categories:", 
                available_categories, 
                default=available_categories if available_categories else [], 
                key=f"category_filter{key_suffix}"
            )
            # Apply category filter for cascading
            if selected_categories:
                current_filtered_df = current_filtered_df[current_filtered_df['Category'].isin(selected_categories)]
    
    # 8. Filter by Manager (eighth level)
    if 'Manager' in current_filtered_df.columns:
        st.sidebar.subheader("👨‍💼 Filter by Manager:")
        available_managers = sorted(current_filtered_df['Manager'].dropna().unique().tolist())
        
        all_managers = st.sidebar.checkbox("All Managers ✕", value=True, key=f"all_managers{key_suffix}")
        if not all_managers:
            selected_managers = st.sidebar.multiselect(
                "Select specific managers:", 
                available_managers, 
                default=available_managers if available_managers else [], 
                key=f"manager_filter{key_suffix}"
            )
            # Apply manager filter for cascading
            if selected_managers:
                current_filtered_df = current_filtered_df[current_filtered_df['Manager'].isin(selected_managers)]
    
    # 9. Filter by Delivery Lead (ninth level)
    if 'Delivery Lead' in current_filtered_df.columns:
        st.sidebar.subheader("🎯 Filter by Delivery Lead:")
        available_delivery_leads = sorted(current_filtered_df['Delivery Lead'].dropna().unique().tolist())
        
        all_delivery_leads = st.sidebar.checkbox("All Delivery Leads ✕", value=True, key=f"all_delivery_leads{key_suffix}")
        if not all_delivery_leads:
            selected_delivery_leads = st.sidebar.multiselect(
                "Select specific delivery leads:", 
                available_delivery_leads, 
                default=available_delivery_leads if available_delivery_leads else [], 
                key=f"delivery_lead_filter{key_suffix}"
            )
            # Apply delivery lead filter for cascading
            if selected_delivery_leads:
                current_filtered_df = current_filtered_df[current_filtered_df['Delivery Lead'].isin(selected_delivery_leads)]
    
    # 10. Filter by Business Unit (tenth level)
    if 'Business Unit' in current_filtered_df.columns:
        st.sidebar.subheader("🏢 Filter by Business Unit:")
        available_business_units = sorted(current_filtered_df['Business Unit'].dropna().unique().tolist())
        
        all_business_units = st.sidebar.checkbox("All Business Units ✕", value=True, key=f"all_business_units{key_suffix}")
        if not all_business_units:
            selected_business_units = st.sidebar.multiselect(
                "Select specific business units:", 
                available_business_units, 
                default=available_business_units if available_business_units else [], 
                key=f"business_unit_filter{key_suffix}"
            )
            # Apply business unit filter for cascading
            if selected_business_units:
                current_filtered_df = current_filtered_df[current_filtered_df['Business Unit'].isin(selected_business_units)]
    
    # 11. Filter by Organizational Unit (eleventh level)
    if 'Organizational Unit' in current_filtered_df.columns:
        st.sidebar.subheader("🏛️ Filter by Organizational Unit:")
        available_org_units = sorted(current_filtered_df['Organizational Unit'].dropna().unique().tolist())
        
        all_org_units = st.sidebar.checkbox("All Organizational Units ✕", value=True, key=f"all_org_units{key_suffix}")
        if not all_org_units:
            selected_org_units = st.sidebar.multiselect(
                "Select specific organizational units:", 
                available_org_units, 
                default=available_org_units if available_org_units else [], 
                key=f"org_unit_filter{key_suffix}"
            )
            # Apply organizational unit filter for cascading
            if selected_org_units:
                current_filtered_df = current_filtered_df[current_filtered_df['Organizational Unit'].isin(selected_org_units)]
    
    # 12. Filter by State (twelfth level)
    if 'State' in current_filtered_df.columns:
        st.sidebar.subheader("📍 Filter by State:")
        available_states = sorted(current_filtered_df['State'].dropna().unique().tolist())
        
        all_states = st.sidebar.checkbox("All States ✕", value=True, key=f"all_states{key_suffix}")
        if not all_states:
            selected_states = st.sidebar.multiselect(
                "Select specific states:", 
                available_states, 
                default=available_states if available_states else [], 
                key=f"state_filter{key_suffix}"
            )
            # Apply state filter for cascading
            if selected_states:
                current_filtered_df = current_filtered_df[current_filtered_df['State'].isin(selected_states)]
    
    # 13. Filter by Service Line (thirteenth level)
    if 'Service Line' in current_filtered_df.columns:
        st.sidebar.subheader("🔧 Filter by Service Line:")
        available_service_lines = sorted(current_filtered_df['Service Line'].dropna().unique().tolist())
        
        all_service_lines = st.sidebar.checkbox("All Service Lines ✕", value=True, key=f"all_service_lines{key_suffix}")
        if not all_service_lines:
            selected_service_lines = st.sidebar.multiselect(
                "Select specific service lines:", 
                available_service_lines, 
                default=available_service_lines if available_service_lines else [], 
                key=f"service_line_filter{key_suffix}"
            )
            # Apply service line filter for cascading
            if selected_service_lines:
                current_filtered_df = current_filtered_df[current_filtered_df['Service Line'].isin(selected_service_lines)]
    
    # 14. Filter by Project Type (fourteenth level)
    if 'Project type' in current_filtered_df.columns:
        st.sidebar.subheader("📋 Filter by Project Type:")
        available_project_types = sorted(current_filtered_df['Project type'].dropna().unique().tolist())
        
        all_project_types = st.sidebar.checkbox("All Project Types ✕", value=True, key=f"all_project_types{key_suffix}")
        if not all_project_types:
            selected_project_types = st.sidebar.multiselect(
                "Select specific project types:", 
                available_project_types, 
                default=available_project_types if available_project_types else [], 
                key=f"project_type_filter{key_suffix}"
            )
            # Apply project type filter for cascading
            if selected_project_types:
                current_filtered_df = current_filtered_df[current_filtered_df['Project type'].isin(selected_project_types)]
    
    # 15. Filter by Primary Role (fifteenth level - final filter)
    if 'Primary Role' in current_filtered_df.columns:
        st.sidebar.subheader("👤 Filter by Primary Role:")
        available_primary_roles = sorted(current_filtered_df['Primary Role'].dropna().unique().tolist())
        
        all_primary_roles = st.sidebar.checkbox("All Primary Roles ✕", value=True, key=f"all_primary_roles{key_suffix}")
        if not all_primary_roles:
            selected_primary_roles = st.sidebar.multiselect(
                "Select specific primary roles:", 
                available_primary_roles, 
                default=available_primary_roles if available_primary_roles else [], 
                key=f"primary_role_filter{key_suffix}"
            )
            # Apply primary role filter (final filter)
            if selected_primary_roles:
                current_filtered_df = current_filtered_df[current_filtered_df['Primary Role'].isin(selected_primary_roles)]
    
    # Show filter summary
    total_records = len(original_df)
    filtered_records = len(current_filtered_df)
    st.sidebar.markdown("---")
    st.sidebar.markdown("📊 **Filter Summary**")
    st.sidebar.write(f"**Total Records:** {total_records:,}")
    st.sidebar.write(f"**Filtered Records:** {filtered_records:,}")
    st.sidebar.write(f"**Filtered:** {((filtered_records/total_records)*100):.1f}%")
    
    return current_filtered_df

# Load data function (shared between pages)
def load_and_process_data(file_source, sheet_name=None):
    """Load and process data - Month field creation now handled in filtering function"""
    if isinstance(file_source, str) and file_source == "default":
        default_file = "Report.xlsx"
        if os.path.exists(default_file):
            if sheet_name:
                df = pd.read_excel(default_file, sheet_name=sheet_name)
            else:
                excel_file = pd.ExcelFile(default_file)
                df = pd.read_excel(default_file, sheet_name=excel_file.sheet_names[0])
        else:
            return None
    else:
        df = pd.read_excel(file_source, sheet_name=sheet_name)
    
    return df

# Function to create billable/non-billable analysis
def create_utilization_analysis(df):
    """Create employee-level utilization analysis grouped by month"""
    if df is None or df.empty:
        st.error("No data available for analysis")
        return
    
    # Check required columns
    required_columns = ['User', 'Month', 'Total', 'Type']
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        st.error(f"Missing required columns: {', '.join(missing_columns)}")
        return
    
    # Filter for billable types only for utilization calculation
    billable_types = ['Billable']
    
    # Calculate Total Logged Hours = sum of Total for all Type options for each user/month
    # Group by User and Month and sum Total for all types
    grouped = df.groupby(['User', 'Month']).agg({
        'Total': 'sum'
    }).reset_index()
    grouped.rename(columns={'Total': 'Logged Hours'}, inplace=True)
    
    # Calculate billable hours for each user/month (only for Billable type)
    billable_df = df[df['Type'].isin(billable_types)].groupby(['User', 'Month']).agg({
        'Total': 'sum'
    }).reset_index()
    billable_df.rename(columns={'Total': 'Billable Hours'}, inplace=True)
    
    # Merge to get utilization
    utilization_df = grouped.merge(billable_df, on=['User', 'Month'], how='left')
    utilization_df['Billable Hours'] = utilization_df['Billable Hours'].fillna(0)
    
    # Calculate utilization percentage
    utilization_df['Utilization %'] = (utilization_df['Billable Hours'] / utilization_df['Logged Hours'] * 100).round(2)
    utilization_df['Utilization %'] = utilization_df['Utilization %'].fillna(0)
    
    # Format the output
    utilization_df = utilization_df.rename(columns={
        'Logged Hours': 'Total Logged Hours'
    })
    
    # Sort by User and Month
    utilization_df = utilization_df.sort_values(['User', 'Month'])
    
    return utilization_df

# Page logic
if page == "📊 Data View":
    st.markdown("Upload an Excel file to view its contents exactly as they appear in the spreadsheet.")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "📁 Choose an Excel file",
        type=['xlsx', 'xls'],
        help="Select an Excel file to view its contents"
    )
    
    # If no file is uploaded, use the default Report.xlsx
    if uploaded_file is None:
        default_file = "Report.xlsx"
        if os.path.exists(default_file):
            st.info(f"📁 No file uploaded. Loading default file: {default_file}")
            
            try:
                # Load the default Excel file
                excel_file = pd.ExcelFile(default_file)
                sheet_names = excel_file.sheet_names
                
                # Show file information
                st.sidebar.header("📄 File Information")
                st.sidebar.write(f"**File:** {default_file}")
                st.sidebar.write(f"**Sheets:** {len(sheet_names)}")
                for i, sheet in enumerate(sheet_names, 1):
                    st.sidebar.write(f"  {i}. {sheet}")
                
                # Sheet selection
                if len(sheet_names) > 1:
                    selected_sheet = st.sidebar.selectbox("📋 Select Sheet:", sheet_names)
                else:
                    selected_sheet = sheet_names[0]
                    st.sidebar.write(f"**Sheet:** {selected_sheet}")
                
                # Load data from selected sheet
                df = load_and_process_data("default", selected_sheet)
                
                if df is not None:
                    # Apply cascading filters
                    filtered_df = create_cascading_filters(df, "_data_view")
                    
                    # Main content area
                    st.header(f"📊 Data View: {selected_sheet}")
                    
                    # Show row count
                    total_rows = len(df)
                    filtered_rows = len(filtered_df)
                    st.write(f"**Total Records:** {total_rows:,} | **Filtered Records:** {filtered_rows:,}")
                    
                # Add dynamic graphs
                if not filtered_df.empty:
                    st.markdown("---")
                    st.subheader("📈 Dynamic Visualizations")
                    
                    # Create columns for graphs
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Type distribution pie chart
                        if 'Type' in filtered_df.columns:
                            type_counts = filtered_df['Type'].value_counts()
                            if not type_counts.empty:
                                fig_pie = px.pie(
                                    values=type_counts.values,
                                    names=type_counts.index,
                                    title="📊 Distribution by Work Type",
                                    color_discrete_sequence=px.colors.qualitative.Set3
                                )
                                fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                                st.plotly_chart(fig_pie, use_container_width=True)
                    
                    with col2:
                        # Month distribution bar chart
                        if 'Month' in filtered_df.columns:
                            month_counts = filtered_df['Month'].value_counts()
                            if not month_counts.empty:
                                fig_bar = px.bar(
                                    x=month_counts.index,
                                    y=month_counts.values,
                                    title="📅 Records by Month",
                                    labels={'x': 'Month', 'y': 'Record Count'},
                                    color=month_counts.values,
                                    color_continuous_scale='Blues'
                                )
                                fig_bar.update_layout(showlegend=False)
                                st.plotly_chart(fig_bar, use_container_width=True)
                    
                    # Additional row of visualizations
                    col3, col4 = st.columns(2)
                    
                    with col3:
                        # User activity heatmap (if we have users and dates)
                        if 'User' in filtered_df.columns and 'Total' in filtered_df.columns:
                            user_totals = filtered_df.groupby('User')['Total'].sum().sort_values(ascending=False).head(10)
                            if not user_totals.empty:
                                fig_user = px.bar(
                                    x=user_totals.values,
                                    y=user_totals.index,
                                    orientation='h',
                                    title="👥 Top 10 Users by Total Hours",
                                    labels={'x': 'Total Hours', 'y': 'User'},
                                    color=user_totals.values,
                                    color_continuous_scale='Viridis'
                                )
                                fig_user.update_layout(showlegend=False, height=400)
                                st.plotly_chart(fig_user, use_container_width=True)
                    
                    with col4:
                        # Weekly trend analysis
                        if 'Week Number' in filtered_df.columns and 'Total' in filtered_df.columns:
                            weekly_totals = filtered_df.groupby('Week Number')['Total'].sum().reset_index()
                            if not weekly_totals.empty:
                                fig_weekly = px.line(
                                    weekly_totals,
                                    x='Week Number',
                                    y='Total',
                                    title="📈 Weekly Hours Trend",
                                    labels={'Total': 'Total Hours', 'Week Number': 'Week'},
                                    markers=True
                                )
                                fig_weekly.update_traces(line_color='#FF6B6B', marker_color='#FF6B6B')
                                st.plotly_chart(fig_weekly, use_container_width=True)
                    
                    # Full-width visualizations
                    if 'User' in filtered_df.columns and 'Type' in filtered_df.columns and 'Total' in filtered_df.columns:
                        st.subheader("🔍 Advanced Analytics")
                        
                        # User-Type heatmap
                        user_type_matrix = filtered_df.pivot_table(
                            values='Total', 
                            index='User', 
                            columns='Type', 
                            aggfunc='sum', 
                            fill_value=0
                        ).head(15)  # Limit to top 15 users for readability
                        
                        if not user_type_matrix.empty:
                            fig_heatmap = px.imshow(
                                user_type_matrix.values,
                                x=user_type_matrix.columns,
                                y=user_type_matrix.index,
                                title="🔥 User vs Work Type Heatmap (Hours)",
                                labels=dict(x="Work Type", y="User", color="Hours"),
                                color_continuous_scale='RdYlBu_r'
                            )
                            fig_heatmap.update_layout(height=500)
                            st.plotly_chart(fig_heatmap, use_container_width=True)
                    
                    # Time series chart if applicable
                    if 'Week starts on' in filtered_df.columns and 'Total' in filtered_df.columns:
                        st.subheader("📅 Time Series Analysis")
                        
                        # Daily/Weekly time series
                        weekly_hours = filtered_df.groupby('Week starts on')['Total'].sum().reset_index()
                        if not weekly_hours.empty:
                            fig_line = px.line(
                                weekly_hours,
                                x='Week starts on',
                                y='Total',
                                title="⏰ Total Hours Over Time",
                                labels={'Total': 'Total Hours', 'Week starts on': 'Week Start Date'}
                            )
                            fig_line.update_traces(line_color='#4ECDC4', line_width=3)
                            fig_line.update_layout(height=400)
                            st.plotly_chart(fig_line, use_container_width=True)
                        
                        # Multi-line chart by type over time
                        if 'Type' in filtered_df.columns:
                            time_type_data = filtered_df.groupby(['Week starts on', 'Type'])['Total'].sum().reset_index()
                            if not time_type_data.empty:
                                fig_multiline = px.line(
                                    time_type_data,
                                    x='Week starts on',
                                    y='Total',
                                    color='Type',
                                    title="📊 Hours by Work Type Over Time",
                                    labels={'Total': 'Total Hours', 'Week starts on': 'Week Start Date'}
                                )
                                fig_multiline.update_layout(height=400)
                                st.plotly_chart(fig_multiline, use_container_width=True)
                    
                    # Summary statistics cards
                    if 'Total' in filtered_df.columns:
                        st.subheader("📊 Summary Statistics")
                        
                        col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
                        
                        total_hours = filtered_df['Total'].sum()
                        avg_hours = filtered_df['Total'].mean()
                        max_hours = filtered_df['Total'].max()
                        min_hours = filtered_df['Total'].min()
                        
                        with col_stat1:
                            st.metric("📈 Total Hours", f"{total_hours:,.1f}")
                        with col_stat2:
                            st.metric("📊 Average Hours", f"{avg_hours:.1f}")
                        with col_stat3:
                            st.metric("🔝 Maximum Hours", f"{max_hours:.1f}")
                        with col_stat4:
                            st.metric("🔻 Minimum Hours", f"{min_hours:.1f}")
                        
                        # Distribution analysis
                        if len(filtered_df) > 0:
                            col_dist1, col_dist2 = st.columns(2)
                            
                            with col_dist1:
                                # Hours distribution histogram
                                fig_hist = px.histogram(
                                    filtered_df,
                                    x='Total',
                                    nbins=20,
                                    title="📊 Hours Distribution",
                                    labels={'Total': 'Hours', 'count': 'Frequency'},
                                    color_discrete_sequence=['#FF9999']
                                )
                                st.plotly_chart(fig_hist, use_container_width=True)
                            
                            with col_dist2:
                                # Box plot by type (if available)
                                if 'Type' in filtered_df.columns:
                                    fig_box = px.box(
                                        filtered_df,
                                        x='Type',
                                        y='Total',
                                        title="📦 Hours Distribution by Work Type",
                                        labels={'Total': 'Hours', 'Type': 'Work Type'}
                                    )
                                    fig_box.update_layout(xaxis_tickangle=45)
                                    st.plotly_chart(fig_box, use_container_width=True)
                
                st.markdown("---")
                
                # Display the filtered data
                st.dataframe(
                    filtered_df,
                    use_container_width=True,
                    height=400
                )
                
                # Column information
                st.markdown("---")
                st.subheader("📋 Column Information")
                
                # Create two columns for column info
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Column Names and Types:**")
                    for i, (col, dtype) in enumerate(filtered_df.dtypes.items(), 1):
                        st.write(f"{i}. **{col}** ({dtype})")
                
                with col2:
                    st.write("**Data Summary:**")
                    st.write(f"• **Rows:** {len(filtered_df):,}")
                    st.write(f"• **Columns:** {len(filtered_df.columns)}")
                    if filtered_df.select_dtypes(include=['number']).empty == False:
                        numeric_cols = filtered_df.select_dtypes(include=['number']).columns
                        st.write(f"• **Numeric Columns:** {len(numeric_cols)}")
                    if filtered_df.select_dtypes(include=['object']).empty == False:
                        text_cols = filtered_df.select_dtypes(include=['object']).columns
                        st.write(f"• **Text Columns:** {len(text_cols)}")
                
                # Download button
                st.markdown("---")
                if st.button("📥 Download Filtered Data as CSV"):
                    csv = filtered_df.to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name=f"filtered_data_{selected_sheet}.csv",
                        mime="text/csv"
                    )
                
                # Add Detailed Information Tables with Graphs
                st.markdown("---")
                st.header("📊 Detailed Information Tables & Analytics")
                
                # Create tabs for different detailed views
                tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
                    "💰 Billing Analysis", 
                    "👥 Team Analytics", 
                    "🏢 Organization View", 
                    "🎯 Service & Project Analysis",
                    "📈 Performance Metrics",
                    "💳 Dedicated Billing Type Analysis"
                ])
                
                with tab1:
                    st.subheader("💰 Billing Type & Category Analysis")
                    
                    # Billing Type Analysis
                    if 'Billing type' in filtered_df.columns and 'Total' in filtered_df.columns:
                        billing_analysis = filtered_df.groupby('Billing type').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        billing_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Unique Users']
                        billing_analysis = billing_analysis.reset_index()
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write("**📊 Billing Type Summary Table**")
                            st.dataframe(billing_analysis, use_container_width=True)
                        
                        with col2:
                            # Billing type pie chart
                            fig_billing_pie = px.pie(
                                billing_analysis,
                                values='Total Hours',
                                names='Billing type',
                                title="💰 Hours Distribution by Billing Type",
                                color_discrete_sequence=px.colors.qualitative.Set3
                            )
                            st.plotly_chart(fig_billing_pie, use_container_width=True)
                        
                        # Category Analysis
                        if 'Category' in filtered_df.columns:
                            category_analysis = filtered_df.groupby('Category').agg({
                                'Total': ['sum', 'count', 'mean'],
                                'User': 'nunique'
                            }).round(2)
                            category_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Unique Users']
                            category_analysis = category_analysis.reset_index()
                            
                            st.write("**📂 Category Analysis**")
                            
                            col3, col4 = st.columns(2)
                            
                            with col3:
                                st.dataframe(category_analysis, use_container_width=True)
                            
                            with col4:
                                # Category bar chart
                                fig_category_bar = px.bar(
                                    category_analysis.head(10),
                                    x='Category',
                                    y='Total Hours',
                                    title="📂 Top 10 Categories by Hours",
                                    color='Total Hours',
                                    color_continuous_scale='Viridis'
                                )
                                fig_category_bar.update_layout(xaxis_tickangle=45)
                                st.plotly_chart(fig_category_bar, use_container_width=True)
                
                with tab2:
                    st.subheader("👥 Team & Management Analytics")
                    
                    # Manager Analysis
                    if 'Manager' in filtered_df.columns and 'Total' in filtered_df.columns:
                        manager_analysis = filtered_df.groupby('Manager').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique',
                            'Billing type': lambda x: x.mode().iloc[0] if not x.mode().empty else 'N/A'
                        }).round(2)
                        manager_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Team Size', 'Primary Billing Type']
                        manager_analysis = manager_analysis.reset_index()
                        
                        st.write("**👨‍💼 Manager Performance Table**")
                        st.dataframe(manager_analysis, use_container_width=True)
                        
                        # Manager performance charts
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Manager total hours
                            fig_mgr_hours = px.bar(
                                manager_analysis.head(10),
                                x='Manager',
                                y='Total Hours',
                                title="👨‍💼 Top Managers by Total Hours",
                                color='Total Hours',
                                color_continuous_scale='Blues'
                            )
                            fig_mgr_hours.update_layout(xaxis_tickangle=45)
                            st.plotly_chart(fig_mgr_hours, use_container_width=True)
                        
                        with col2:
                            # Manager team size
                            fig_mgr_team = px.scatter(
                                manager_analysis,
                                x='Team Size',
                                y='Total Hours',
                                size='Average Hours',
                                hover_name='Manager',
                                title="👥 Manager Team Size vs Total Hours",
                                color='Team Size',
                                color_continuous_scale='Reds'
                            )
                            st.plotly_chart(fig_mgr_team, use_container_width=True)
                    
                    # Delivery Lead Analysis
                    if 'Delivery Lead' in filtered_df.columns:
                        delivery_analysis = filtered_df.groupby('Delivery Lead').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        delivery_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Team Members']
                        delivery_analysis = delivery_analysis.reset_index()
                        
                        st.write("**🎯 Delivery Lead Performance**")
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            st.dataframe(delivery_analysis, use_container_width=True)
                        
                        with col4:
                            # Delivery lead heatmap
                            fig_dl_heatmap = px.bar(
                                delivery_analysis.head(8),
                                x='Delivery Lead',
                                y='Total Hours',
                                title="🎯 Delivery Lead Performance",
                                color='Team Members',
                                color_continuous_scale='Greens'
                            )
                            fig_dl_heatmap.update_layout(xaxis_tickangle=45)
                            st.plotly_chart(fig_dl_heatmap, use_container_width=True)
                
                with tab3:
                    st.subheader("🏢 Organizational Structure Analysis")
                    
                    # Business Unit Analysis
                    if 'Business Unit' in filtered_df.columns and 'Total' in filtered_df.columns:
                        bu_analysis = filtered_df.groupby('Business Unit').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique',
                            'Manager': 'nunique'
                        }).round(2)
                        bu_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users', 'Number of Managers']
                        bu_analysis = bu_analysis.reset_index()
                        
                        st.write("**🏢 Business Unit Analysis**")
                        st.dataframe(bu_analysis, use_container_width=True)
                        
                        # Business unit visualization
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            fig_bu_treemap = px.treemap(
                                bu_analysis,
                                path=['Business Unit'],
                                values='Total Hours',
                                title="🏢 Business Unit Hours Distribution",
                                color='Total Hours',
                                color_continuous_scale='RdYlBu'
                            )
                            st.plotly_chart(fig_bu_treemap, use_container_width=True)
                        
                        with col2:
                            fig_bu_scatter = px.scatter(
                                bu_analysis,
                                x='Total Users',
                                y='Total Hours',
                                size='Number of Managers',
                                hover_name='Business Unit',
                                title="🏢 Business Unit Efficiency",
                                color='Average Hours',
                                color_continuous_scale='Viridis'
                            )
                            st.plotly_chart(fig_bu_scatter, use_container_width=True)
                    
                    # Organizational Unit Analysis
                    if 'Organizational Unit' in filtered_df.columns:
                        org_analysis = filtered_df.groupby('Organizational Unit').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        org_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users']
                        org_analysis = org_analysis.reset_index()
                        
                        st.write("**🏛️ Organizational Unit Breakdown**")
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            st.dataframe(org_analysis, use_container_width=True)
                        
                        with col4:
                            fig_org_donut = px.pie(
                                org_analysis,
                                values='Total Hours',
                                names='Organizational Unit',
                                title="🏛️ Organizational Unit Distribution",
                                hole=0.4,
                                color_discrete_sequence=px.colors.qualitative.Pastel
                            )
                            st.plotly_chart(fig_org_donut, use_container_width=True)
                    
                    # State Analysis
                    if 'State' in filtered_df.columns:
                        state_analysis = filtered_df.groupby('State').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        state_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users']
                        state_analysis = state_analysis.reset_index()
                        
                        st.write("**📍 Geographic Distribution (State)**")
                        col5, col6 = st.columns(2)
                        
                        with col5:
                            st.dataframe(state_analysis, use_container_width=True)
                        
                        with col6:
                            fig_state_bar = px.bar(
                                state_analysis,
                                x='State',
                                y='Total Hours',
                                title="📍 Hours by State",
                                color='Total Users',
                                color_continuous_scale='oranges'
                            )
                            fig_state_bar.update_layout(xaxis_tickangle=45)
                            st.plotly_chart(fig_state_bar, use_container_width=True)
                
                with tab4:
                    st.subheader("🎯 Service Line & Project Analysis")
                    
                    # Service Line Analysis
                    if 'Service Line' in filtered_df.columns and 'Total' in filtered_df.columns:
                        service_analysis = filtered_df.groupby('Service Line').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique',
                            'Project type': 'nunique'
                        }).round(2)
                        service_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users', 'Project Types']
                        service_analysis = service_analysis.reset_index()
                        
                        st.write("**🔧 Service Line Performance**")
                        st.dataframe(service_analysis, use_container_width=True)
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            fig_service_bar = px.bar(
                                service_analysis.head(10),
                                x='Service Line',
                                y='Total Hours',
                                title="🔧 Service Line Hours",
                                color='Total Hours',
                                color_continuous_scale='Plasma'
                            )
                            fig_service_bar.update_layout(xaxis_tickangle=45)
                            st.plotly_chart(fig_service_bar, use_container_width=True)
                        
                        with col2:
                            fig_service_bubble = px.scatter(
                                service_analysis,
                                x='Total Users',
                                y='Average Hours',
                                size='Total Hours',
                                hover_name='Service Line',
                                title="🔧 Service Line Efficiency Matrix",
                                color='Project Types',
                                color_continuous_scale='Cividis'
                            )
                            st.plotly_chart(fig_service_bubble, use_container_width=True)
                    
                    # Project Type Analysis
                    if 'Project type' in filtered_df.columns:
                        project_analysis = filtered_df.groupby('Project type').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        project_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users']
                        project_analysis = project_analysis.reset_index()
                        
                        st.write("**📋 Project Type Analysis**")
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            st.dataframe(project_analysis, use_container_width=True)
                        
                        with col4:
                            fig_project_sunburst = px.sunburst(
                                filtered_df.head(100),  # Limit for performance
                                path=['Project type', 'Service Line'] if 'Service Line' in filtered_df.columns else ['Project type'],
                                values='Total',
                                title="📋 Project Type Hierarchy"
                            )
                            st.plotly_chart(fig_project_sunburst, use_container_width=True)
                    
                    # Primary Role Analysis
                    if 'Primary Role' in filtered_df.columns:
                        role_analysis = filtered_df.groupby('Primary Role').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        role_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users']
                        role_analysis = role_analysis.reset_index()
                        
                        st.write("**👤 Primary Role Distribution**")
                        col5, col6 = st.columns(2)
                        
                        with col5:
                            st.dataframe(role_analysis, use_container_width=True)
                        
                        with col6:
                            fig_role_polar = px.bar_polar(
                                role_analysis.head(8),
                                r='Total Hours',
                                theta='Primary Role',
                                title="👤 Primary Role Hours (Polar)",
                                color='Total Hours',
                                color_continuous_scale='Rainbow'
                            )
                            st.plotly_chart(fig_role_polar, use_container_width=True)
                
                with tab5:
                    st.subheader("📈 Performance Metrics & KPIs")
                    
                    # Cross-functional analysis
                    if all(col in filtered_df.columns for col in ['Manager', 'Delivery Lead', 'Business Unit', 'Total']):
                        st.write("**🎯 Cross-Functional Performance Matrix**")
                        
                        # Create performance matrix
                        perf_matrix = filtered_df.groupby(['Manager', 'Business Unit']).agg({
                            'Total': 'sum',
                            'User': 'nunique',
                            'Delivery Lead': 'nunique'
                        }).reset_index()
                        perf_matrix.columns = ['Manager', 'Business Unit', 'Total Hours', 'Team Size', 'Delivery Leads']
                        
                        # Performance efficiency calculation
                        perf_matrix['Hours per Person'] = (perf_matrix['Total Hours'] / perf_matrix['Team Size']).round(2)
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.dataframe(perf_matrix, use_container_width=True)
                        
                        with col2:
                            fig_perf_3d = px.scatter_3d(
                                perf_matrix,
                                x='Team Size',
                                y='Total Hours',
                                z='Hours per Person',
                                color='Business Unit',
                                hover_name='Manager',
                                title="🎯 3D Performance Analysis",
                                size='Total Hours'
                            )
                            st.plotly_chart(fig_perf_3d, use_container_width=True)
                    
                    # Time-based performance metrics
                    if all(col in filtered_df.columns for col in ['Week starts on', 'User', 'Total', 'Type']):
                        st.write("**⏰ Time-Based Performance Trends**")
                        
                        # Weekly performance by user
                        weekly_user_perf = filtered_df.groupby(['Week starts on', 'User']).agg({
                            'Total': 'sum'
                        }).reset_index()
                        
                        # Top performers over time
                        top_users = filtered_df.groupby('User')['Total'].sum().nlargest(5).index
                        top_user_trends = weekly_user_perf[weekly_user_perf['User'].isin(top_users)]
                        
                        fig_trends = px.line(
                            top_user_trends,
                            x='Week starts on',
                            y='Total',
                            color='User',
                            title="⭐ Top 5 Performers - Weekly Trends",
                            markers=True
                        )
                        st.plotly_chart(fig_trends, use_container_width=True)
                    
                    # Efficiency Dashboard
                    if 'Total' in filtered_df.columns:
                        st.write("**⚡ Efficiency Dashboard**")
                        
                        # Key metrics
                        col1, col2, col3, col4 = st.columns(4)
                        
                        total_workforce = filtered_df['User'].nunique() if 'User' in filtered_df.columns else 0
                        total_hours = filtered_df['Total'].sum()
                        avg_hours_per_person = total_hours / total_workforce if total_workforce > 0 else 0
                        total_records = len(filtered_df)
                        
                        with col1:
                            st.metric("👥 Total Workforce", f"{total_workforce:,}")
                        with col2:
                            st.metric("⏰ Total Hours", f"{total_hours:,.1f}")
                        with col3:
                            st.metric("📊 Avg Hours/Person", f"{avg_hours_per_person:.1f}")
                        with col4:
                            st.metric("📝 Total Records", f"{total_records:,}")
                        
                        # Efficiency quadrant analysis
                        if all(col in filtered_df.columns for col in ['User', 'Total']):
                            user_stats = filtered_df.groupby('User').agg({
                                'Total': ['sum', 'count']
                            }).round(2)
                            user_stats.columns = ['Total Hours', 'Number of Entries']
                            user_stats = user_stats.reset_index()
                            
                            # Add quadrant classification
                            median_hours = user_stats['Total Hours'].median()
                            median_entries = user_stats['Number of Entries'].median()
                            
                            def classify_quadrant(row):
                                if row['Total Hours'] >= median_hours and row['Number of Entries'] >= median_entries:
                                    return "🌟 High Productivity"
                                elif row['Total Hours'] >= median_hours and row['Number of Entries'] < median_entries:
                                    return "🎯 Efficient"
                                elif row['Total Hours'] < median_hours and row['Number of Entries'] >= median_entries:
                                    return "⚡ Active"
                                else:
                                    return "💡 Development Opportunity"
                            
                            user_stats['Performance Quadrant'] = user_stats.apply(classify_quadrant, axis=1)
                            
                            fig_quadrant = px.scatter(
                                user_stats,
                                x='Number of Entries',
                                y='Total Hours',
                                color='Performance Quadrant',
                                hover_name='User',
                                title="🎯 User Performance Quadrant Analysis",
                                size='Total Hours'
                            )
                            
                            # Add quadrant lines
                            fig_quadrant.add_hline(y=median_hours, line_dash="dash", line_color="gray", annotation_text="Median Hours")
                            fig_quadrant.add_vline(x=median_entries, line_dash="dash", line_color="gray", annotation_text="Median Entries")
                            
                            st.plotly_chart(fig_quadrant, use_container_width=True)
                            
                            # Quadrant summary
                            quadrant_summary = user_stats['Performance Quadrant'].value_counts()
                            st.write("**📊 Performance Quadrant Summary:**")
                            for quadrant, count in quadrant_summary.items():
                                st.write(f"• **{quadrant}:** {count} users ({(count/len(user_stats)*100):.1f}%)")
                
                with tab6:
                    st.subheader("💳 Comprehensive Billing Type Analysis")
                    
                    if 'Billing type' in filtered_df.columns and 'Total' in filtered_df.columns:
                        # Create comprehensive billing type analysis
                        st.markdown("### 📊 Complete Billing Type Breakdown")
                        
                        # Main billing analysis with additional metrics
                        billing_comprehensive = filtered_df.groupby('Billing type').agg({
                            'Total': ['sum', 'count', 'mean', 'median', 'std', 'min', 'max'],
                            'User': ['nunique'],
                            'Week Number': 'nunique',
                            'Month': 'nunique'
                        }).round(2)
                        
                        # Flatten column names
                        billing_comprehensive.columns = [
                            'Total Hours', 'Number of Records', 'Average Hours', 'Median Hours', 
                            'Std Dev Hours', 'Min Hours', 'Max Hours', 'Unique Users', 
                            'Weeks Covered', 'Months Covered'
                        ]
                        billing_comprehensive = billing_comprehensive.reset_index()
                        
                        # Add calculated metrics
                        billing_comprehensive['Hours per User'] = (billing_comprehensive['Total Hours'] / billing_comprehensive['Unique Users']).round(2)
                        billing_comprehensive['Records per User'] = (billing_comprehensive['Number of Records'] / billing_comprehensive['Unique Users']).round(2)
                        billing_comprehensive['% of Total Hours'] = (billing_comprehensive['Total Hours'] / billing_comprehensive['Total Hours'].sum() * 100).round(2)
                        billing_comprehensive['Efficiency Score'] = (billing_comprehensive['Total Hours'] / billing_comprehensive['Number of Records']).round(2)
                        
                        # Display comprehensive table
                        st.write("**📋 Complete Billing Type Statistics**")
                        st.dataframe(billing_comprehensive, use_container_width=True, height=300)
                        
                        # Key insights section
                        st.markdown("### 🎯 Key Insights")
                        col1, col2, col3, col4 = st.columns(4)
                        
                        total_billing_types = len(billing_comprehensive)
                        highest_hours_type = billing_comprehensive.loc[billing_comprehensive['Total Hours'].idxmax(), 'Billing type']
                        most_users_type = billing_comprehensive.loc[billing_comprehensive['Unique Users'].idxmax(), 'Billing type']
                        highest_efficiency_type = billing_comprehensive.loc[billing_comprehensive['Efficiency Score'].idxmax(), 'Billing type']
                        
                        with col1:
                            st.metric("📊 Total Billing Types", total_billing_types)
                        with col2:
                            st.metric("🏆 Highest Hours Type", highest_hours_type)
                        with col3:
                            st.metric("👥 Most Users Type", most_users_type)
                        with col4:
                            st.metric("⚡ Most Efficient Type", highest_efficiency_type)
                        
                        # Advanced visualizations
                        st.markdown("### 📈 Advanced Billing Type Visualizations")
                        
                        # Row 1: Main distribution charts
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Enhanced pie chart with percentages
                            fig_pie_enhanced = px.pie(
                                billing_comprehensive,
                                values='Total Hours',
                                names='Billing type',
                                title="💰 Billing Type Distribution (Hours)",
                                color_discrete_sequence=px.colors.qualitative.Set3,
                                hover_data=['Unique Users', 'Average Hours']
                            )
                            fig_pie_enhanced.update_traces(
                                textposition='inside',
                                textinfo='percent+label',
                                hovertemplate='<b>%{label}</b><br>Hours: %{value}<br>Percentage: %{percent}<br>Users: %{customdata[0]}<br>Avg Hours: %{customdata[1]}<extra></extra>'
                            )
                            st.plotly_chart(fig_pie_enhanced, use_container_width=True)
                        
                        with col2:
                            # Horizontal bar chart with multiple metrics
                            fig_bar_multi = px.bar(
                                billing_comprehensive,
                                y='Billing type',
                                x='Total Hours',
                                title="📊 Total Hours by Billing Type",
                                color='Unique Users',
                                color_continuous_scale='Viridis',
                                orientation='h'
                            )
                            fig_bar_multi.update_layout(height=400)
                            st.plotly_chart(fig_bar_multi, use_container_width=True)
                        
                        # Row 2: Advanced analytics
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            # Efficiency vs Usage scatter plot
                            fig_scatter_eff = px.scatter(
                                billing_comprehensive,
                                x='Number of Records',
                                y='Average Hours',
                                size='Total Hours',
                                color='Billing type',
                                title="⚡ Efficiency Analysis: Records vs Average Hours",
                                hover_name='Billing type',
                                hover_data=['Unique Users', 'Efficiency Score']
                            )
                            st.plotly_chart(fig_scatter_eff, use_container_width=True)
                        
                        with col4:
                            # User engagement analysis
                            fig_bubble = px.scatter(
                                billing_comprehensive,
                                x='Unique Users',
                                y='Hours per User',
                                size='Total Hours',
                                color='% of Total Hours',
                                title="👥 User Engagement by Billing Type",
                                hover_name='Billing type',
                                color_continuous_scale='Plasma'
                            )
                            st.plotly_chart(fig_bubble, use_container_width=True)
                        
                        # Row 3: Distribution and range analysis
                        col5, col6 = st.columns(2)
                        
                        with col5:
                            # Box plot for hours distribution
                            if len(filtered_df) > 0:
                                fig_box = px.box(
                                    filtered_df,
                                    x='Billing type',
                                    y='Total',
                                    title="📦 Hours Distribution Range by Billing Type",
                                    color='Billing type'
                                )
                                fig_box.update_layout(xaxis_tickangle=45, showlegend=False)
                                st.plotly_chart(fig_box, use_container_width=True)
                        
                        with col6:
                            # Donut chart for user distribution
                            fig_donut = px.pie(
                                billing_comprehensive,
                                values='Unique Users',
                                names='Billing type',
                                title="👥 User Distribution by Billing Type",
                                hole=0.4,
                                color_discrete_sequence=px.colors.qualitative.Pastel
                            )
                            st.plotly_chart(fig_donut, use_container_width=True)
                        
                        # Full-width advanced charts
                        st.markdown("### 📊 Comprehensive Analysis Charts")
                        
                        # Waterfall chart simulation using bar chart
                        fig_waterfall = px.bar(
                            billing_comprehensive,
                            x='Billing type',
                            y='Total Hours',
                            title="🌊 Billing Type Hours Waterfall View",
                            color='% of Total Hours',
                            color_continuous_scale='RdYlGn',
                            text='Total Hours'
                        )
                        fig_waterfall.update_traces(texttemplate='%{text:.0f}', textposition='outside')
                        fig_waterfall.update_layout(xaxis_tickangle=45, height=500)
                        st.plotly_chart(fig_waterfall, use_container_width=True)
                        
                        # Radar chart for multi-dimensional analysis
                        if len(billing_comprehensive) <= 8:  # Limit for readability
                            # Normalize values for radar chart
                            metrics_for_radar = ['Total Hours', 'Unique Users', 'Average Hours', 'Efficiency Score']
                            radar_data = []
                            
                            for _, row in billing_comprehensive.iterrows():
                                values = []
                                for metric in metrics_for_radar:
                                    # Normalize to 0-100 scale
                                    max_val = billing_comprehensive[metric].max()
                                    min_val = billing_comprehensive[metric].min()
                                    normalized = ((row[metric] - min_val) / (max_val - min_val)) * 100 if max_val != min_val else 50
                                    values.append(normalized)
                                
                                radar_data.append({
                                    'Billing Type': row['Billing type'],
                                    'Total Hours (%)': values[0],
                                    'Unique Users (%)': values[1],
                                    'Average Hours (%)': values[2],
                                    'Efficiency Score (%)': values[3]
                                })
                            
                            # Create radar chart
                            fig_radar = go.Figure()
                            
                            for data in radar_data:
                                fig_radar.add_trace(go.Scatterpolar(
                                    r=[data['Total Hours (%)'], data['Unique Users (%)'], 
                                       data['Average Hours (%)'], data['Efficiency Score (%)'],
                                       data['Total Hours (%)']],  # Close the polygon
                                    theta=['Total Hours', 'Unique Users', 'Average Hours', 'Efficiency Score', 'Total Hours'],
                                    fill='toself',
                                    name=data['Billing Type'],
                                    opacity=0.6
                                ))
                            
                            fig_radar.update_layout(
                                polar=dict(
                                    radialaxis=dict(
                                        visible=True,
                                        range=[0, 100]
                                    )),
                                showlegend=True,
                                title="🎯 Multi-Dimensional Billing Type Comparison (Normalized %)",
                                height=600
                            )
                            st.plotly_chart(fig_radar, use_container_width=True)
                        
                        # Time-based analysis if week/month data available
                        if all(col in filtered_df.columns for col in ['Billing type', 'Week starts on', 'Total']):
                            st.markdown("### ⏰ Time-Based Billing Analysis")
                            
                            # Weekly trend by billing type
                            weekly_billing = filtered_df.groupby(['Week starts on', 'Billing type'])['Total'].sum().reset_index()
                            
                            fig_time_trend = px.line(
                                weekly_billing,
                                x='Week starts on',
                                y='Total',
                                color='Billing type',
                                title="📈 Weekly Billing Type Trends",
                                markers=True
                            )
                            fig_time_trend.update_layout(height=500)
                            st.plotly_chart(fig_time_trend, use_container_width=True)
                            
                            # Heatmap of billing type by week
                            billing_week_pivot = weekly_billing.pivot(index='Week starts on', columns='Billing type', values='Total').fillna(0)
                            
                            if not billing_week_pivot.empty:
                                fig_heatmap_time = px.imshow(
                                    billing_week_pivot.T,
                                    title="🔥 Billing Type Activity Heatmap by Week",
                                    labels=dict(x="Week", y="Billing Type", color="Hours"),
                                    color_continuous_scale='Blues'
                                )
                                fig_heatmap_time.update_layout(height=400)
                                st.plotly_chart(fig_heatmap_time, use_container_width=True)
                        
                        # Summary statistics table
                        st.markdown("### 📈 Statistical Summary")
                        
                        # Create summary statistics
                        summary_stats = {
                            'Metric': [
                                'Total Hours Across All Types',
                                'Average Hours per Billing Type',
                                'Most Common Billing Type (by records)',
                                'Highest Revenue Billing Type',
                                'Most Consistent Billing Type (lowest std dev)',
                                'Billing Type with Most Users'
                            ],
                            'Value': [
                                f"{billing_comprehensive['Total Hours'].sum():,.0f}",
                                f"{billing_comprehensive['Total Hours'].mean():.1f}",
                                billing_comprehensive.loc[billing_comprehensive['Number of Records'].idxmax(), 'Billing type'],
                                billing_comprehensive.loc[billing_comprehensive['Total Hours'].idxmax(), 'Billing type'],
                                billing_comprehensive.loc[billing_comprehensive['Std Dev Hours'].idxmin(), 'Billing type'],
                                billing_comprehensive.loc[billing_comprehensive['Unique Users'].idxmax(), 'Billing type']
                            ]
                        }
                        
                        summary_df = pd.DataFrame(summary_stats)
                        st.dataframe(summary_df, use_container_width=True, hide_index=True)
                        
                        # Download section for billing analysis
                        st.markdown("### 📥 Export Billing Analysis")
                        col_dl1, col_dl2 = st.columns(2)
                        
                        with col_dl1:
                            if st.button("📊 Download Billing Statistics CSV"):
                                csv_billing = billing_comprehensive.to_csv(index=False)
                                st.download_button(
                                    label="Download Billing Statistics",
                                    data=csv_billing,
                                    file_name="billing_type_analysis.csv",
                                    mime="text/csv"
                                )
                        
                        with col_dl2:
                            if st.button("📈 Download Summary Stats CSV"):
                                csv_summary = summary_df.to_csv(index=False)
                                st.download_button(
                                    label="Download Summary Statistics",
                                    data=csv_summary,
                                    file_name="billing_summary_stats.csv",
                                    mime="text/csv"
                                )
                    
                    else:
                        st.warning("⚠️ Billing type or Total columns not found in the data. Please ensure your data contains these columns for comprehensive billing analysis.")
                
            except Exception as e:
                st.error(f"❌ Error loading default file: {str(e)}")
        else:
            st.warning(f"⚠️ Default file '{default_file}' not found. Please upload an Excel file.")
    
    else:
        # Handle uploaded file
        try:
            # Load the uploaded Excel file
            excel_file = pd.ExcelFile(uploaded_file)
            sheet_names = excel_file.sheet_names
            
            # Show file information
            st.sidebar.header("📄 File Information")
            st.sidebar.write(f"**File:** {uploaded_file.name}")
            st.sidebar.write(f"**Size:** {uploaded_file.size:,} bytes")
            st.sidebar.write(f"**Sheets:** {len(sheet_names)}")
            for i, sheet in enumerate(sheet_names, 1):
                st.sidebar.write(f"  {i}. {sheet}")
            
            # Sheet selection
            if len(sheet_names) > 1:
                selected_sheet = st.sidebar.selectbox("📋 Select Sheet:", sheet_names)
            else:
                selected_sheet = sheet_names[0]
                st.sidebar.write(f"**Sheet:** {selected_sheet}")
            
            # Load data from selected sheet
            df = load_and_process_data(uploaded_file, selected_sheet)
            
            if df is not None:
                # Apply cascading filters for uploaded file
                filtered_df = create_cascading_filters(df, "_data_view_upload")
                
                # Main content area
                st.header(f"📊 Data View: {selected_sheet}")
                
                # Show row count
                total_rows = len(df)
                filtered_rows = len(filtered_df)
                st.write(f"**Total Records:** {total_rows:,} | **Filtered Records:** {filtered_rows:,}")
                
                # Add dynamic graphs
                if not filtered_df.empty:
                    st.markdown("---")
                    st.subheader("📈 Dynamic Visualizations")
                    
                    # Create columns for graphs
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Type distribution pie chart
                        if 'Type' in filtered_df.columns:
                            type_counts = filtered_df['Type'].value_counts()
                            if not type_counts.empty:
                                fig_pie = px.pie(
                                    values=type_counts.values,
                                    names=type_counts.index,
                                    title="Distribution by Type"
                                )
                                st.plotly_chart(fig_pie, use_container_width=True)
                    
                    with col2:
                        # Month distribution bar chart
                        if 'Month' in filtered_df.columns:
                            month_counts = filtered_df['Month'].value_counts()
                            if not month_counts.empty:
                                fig_bar = px.bar(
                                    x=month_counts.index,
                                    y=month_counts.values,
                                    title="Records by Month",
                                    labels={'x': 'Month', 'y': 'Count'}
                                )
                                st.plotly_chart(fig_bar, use_container_width=True)
                    
                    # Time series chart if applicable
                    if 'Week starts on' in filtered_df.columns and 'Total' in filtered_df.columns:
                        st.subheader("� Time Series Analysis")
                        weekly_hours = filtered_df.groupby('Week starts on')['Total'].sum().reset_index()
                        if not weekly_hours.empty:
                            fig_line = px.line(
                                weekly_hours,
                                x='Week starts on',
                                y='Total',
                                title="Total Hours Over Time"
                            )
                            st.plotly_chart(fig_line, use_container_width=True)
                
                st.markdown("---")
                
                # Display the filtered data
                st.dataframe(
                    filtered_df,
                    use_container_width=True,
                    height=400
                )
                
                # Column information
                st.markdown("---")
                st.subheader("📋 Column Information")
                
                # Create two columns for column info
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Column Names and Types:**")
                    for i, (col, dtype) in enumerate(filtered_df.dtypes.items(), 1):
                        st.write(f"{i}. **{col}** ({dtype})")
                
                with col2:
                    st.write("**Data Summary:**")
                    st.write(f"• **Rows:** {len(filtered_df):,}")
                    st.write(f"• **Columns:** {len(filtered_df.columns)}")
                    if filtered_df.select_dtypes(include=['number']).empty == False:
                        numeric_cols = filtered_df.select_dtypes(include=['number']).columns
                        st.write(f"• **Numeric Columns:** {len(numeric_cols)}")
                    if filtered_df.select_dtypes(include=['object']).empty == False:
                        text_cols = filtered_df.select_dtypes(include=['object']).columns
                        st.write(f"• **Text Columns:** {len(text_cols)}")
                
                # Download button
                st.markdown("---")
                if st.button("📥 Download Filtered Data as CSV", key="download_data_upload"):
                    csv = filtered_df.to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name=f"filtered_data_{selected_sheet}.csv",
                        mime="text/csv"
                    )
                
                # Add the same detailed information tables for uploaded files
                st.markdown("---")
                st.header("📊 Detailed Information Tables & Analytics")
                
                # Create tabs for different detailed views
                tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
                    "💰 Billing Analysis", 
                    "👥 Team Analytics", 
                    "🏢 Organization View", 
                    "🎯 Service & Project Analysis",
                    "📈 Performance Metrics",
                    "💳 Dedicated Billing Type Analysis"
                ])
                
                with tab1:
                    st.subheader("💰 Billing Type & Category Analysis")
                    
                    # Billing Type Analysis
                    if 'Billing type' in filtered_df.columns and 'Total' in filtered_df.columns:
                        billing_analysis = filtered_df.groupby('Billing type').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        billing_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Unique Users']
                        billing_analysis = billing_analysis.reset_index()
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write("**📊 Billing Type Summary Table**")
                            st.dataframe(billing_analysis, use_container_width=True)
                        
                        with col2:
                            # Billing type pie chart
                            fig_billing_pie = px.pie(
                                billing_analysis,
                                values='Total Hours',
                                names='Billing type',
                                title="💰 Hours Distribution by Billing Type",
                                color_discrete_sequence=px.colors.qualitative.Set3
                            )
                            st.plotly_chart(fig_billing_pie, use_container_width=True)
                        
                        # Category Analysis
                        if 'Category' in filtered_df.columns:
                            category_analysis = filtered_df.groupby('Category').agg({
                                'Total': ['sum', 'count', 'mean'],
                                'User': 'nunique'
                            }).round(2)
                            category_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Unique Users']
                            category_analysis = category_analysis.reset_index()
                            
                            st.write("**📂 Category Analysis**")
                            
                            col3, col4 = st.columns(2)
                            
                            with col3:
                                st.dataframe(category_analysis, use_container_width=True)
                            
                            with col4:
                                # Category bar chart
                                fig_category_bar = px.bar(
                                    category_analysis.head(10),
                                    x='Category',
                                    y='Total Hours',
                                    title="📂 Top 10 Categories by Hours",
                                    color='Total Hours',
                                    color_continuous_scale='Viridis'
                                )
                                fig_category_bar.update_layout(xaxis_tickangle=45)
                                st.plotly_chart(fig_category_bar, use_container_width=True)
                
                with tab2:
                    st.subheader("👥 Team & Management Analytics")
                    
                    # Manager Analysis
                    if 'Manager' in filtered_df.columns and 'Total' in filtered_df.columns:
                        manager_analysis = filtered_df.groupby('Manager').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique',
                            'Billing type': lambda x: x.mode().iloc[0] if not x.mode().empty else 'N/A'
                        }).round(2)
                        manager_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Team Size', 'Primary Billing Type']
                        manager_analysis = manager_analysis.reset_index()
                        
                        st.write("**👨‍💼 Manager Performance Table**")
                        st.dataframe(manager_analysis, use_container_width=True)
                        
                        # Manager performance charts
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Manager total hours
                            fig_mgr_hours = px.bar(
                                manager_analysis.head(10),
                                x='Manager',
                                y='Total Hours',
                                title="👨‍💼 Top Managers by Total Hours",
                                color='Total Hours',
                                color_continuous_scale='Blues'
                            )
                            fig_mgr_hours.update_layout(xaxis_tickangle=45)
                            st.plotly_chart(fig_mgr_hours, use_container_width=True)
                        
                        with col2:
                            # Manager team size
                            fig_mgr_team = px.scatter(
                                manager_analysis,
                                x='Team Size',
                                y='Total Hours',
                                size='Average Hours',
                                hover_name='Manager',
                                title="👥 Manager Team Size vs Total Hours",
                                color='Team Size',
                                color_continuous_scale='Reds'
                            )
                            st.plotly_chart(fig_mgr_team, use_container_width=True)
                    
                    # Delivery Lead Analysis
                    if 'Delivery Lead' in filtered_df.columns:
                        delivery_analysis = filtered_df.groupby('Delivery Lead').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        delivery_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Team Members']
                        delivery_analysis = delivery_analysis.reset_index()
                        
                        st.write("**🎯 Delivery Lead Performance**")
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            st.dataframe(delivery_analysis, use_container_width=True)
                        
                        with col4:
                            # Delivery lead heatmap
                            fig_dl_heatmap = px.bar(
                                delivery_analysis.head(8),
                                x='Delivery Lead',
                                y='Total Hours',
                                title="🎯 Delivery Lead Performance",
                                color='Team Members',
                                color_continuous_scale='Greens'
                            )
                            fig_dl_heatmap.update_layout(xaxis_tickangle=45)
                            st.plotly_chart(fig_dl_heatmap, use_container_width=True)
                
                with tab3:
                    st.subheader("🏢 Organizational Structure Analysis")
                    
                    # Business Unit Analysis
                    if 'Business Unit' in filtered_df.columns and 'Total' in filtered_df.columns:
                        bu_analysis = filtered_df.groupby('Business Unit').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique',
                            'Manager': 'nunique'
                        }).round(2)
                        bu_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users', 'Number of Managers']
                        bu_analysis = bu_analysis.reset_index()
                        
                        st.write("**🏢 Business Unit Analysis**")
                        st.dataframe(bu_analysis, use_container_width=True)
                        
                        # Business unit visualization
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            fig_bu_treemap = px.treemap(
                                bu_analysis,
                                path=['Business Unit'],
                                values='Total Hours',
                                title="🏢 Business Unit Hours Distribution",
                                color='Total Hours',
                                color_continuous_scale='RdYlBu'
                            )
                            st.plotly_chart(fig_bu_treemap, use_container_width=True)
                        
                        with col2:
                            fig_bu_scatter = px.scatter(
                                bu_analysis,
                                x='Total Users',
                                y='Total Hours',
                                size='Number of Managers',
                                hover_name='Business Unit',
                                title="🏢 Business Unit Efficiency",
                                color='Average Hours',
                                color_continuous_scale='Viridis'
                            )
                            st.plotly_chart(fig_bu_scatter, use_container_width=True)
                    
                    # Organizational Unit Analysis
                    if 'Organizational Unit' in filtered_df.columns:
                        org_analysis = filtered_df.groupby('Organizational Unit').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        org_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users']
                        org_analysis = org_analysis.reset_index()
                        
                        st.write("**🏛️ Organizational Unit Breakdown**")
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            st.dataframe(org_analysis, use_container_width=True)
                        
                        with col4:
                            fig_org_donut = px.pie(
                                org_analysis,
                                values='Total Hours',
                                names='Organizational Unit',
                                title="🏛️ Organizational Unit Distribution",
                                hole=0.4,
                                color_discrete_sequence=px.colors.qualitative.Pastel
                            )
                            st.plotly_chart(fig_org_donut, use_container_width=True)
                    
                    # State Analysis
                    if 'State' in filtered_df.columns:
                        state_analysis = filtered_df.groupby('State').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        state_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users']
                        state_analysis = state_analysis.reset_index()
                        
                        st.write("**📍 Geographic Distribution (State)**")
                        col5, col6 = st.columns(2)
                        
                        with col5:
                            st.dataframe(state_analysis, use_container_width=True)
                        
                        with col6:
                            fig_state_bar = px.bar(
                                state_analysis,
                                x='State',
                                y='Total Hours',
                                title="📍 Hours by State",
                                color='Total Users',
                                color_continuous_scale='oranges'
                            )
                            fig_state_bar.update_layout(xaxis_tickangle=45)
                            st.plotly_chart(fig_state_bar, use_container_width=True)
                
                with tab4:
                    st.subheader("🎯 Service Line & Project Analysis")
                    
                    # Service Line Analysis
                    if 'Service Line' in filtered_df.columns and 'Total' in filtered_df.columns:
                        service_analysis = filtered_df.groupby('Service Line').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique',
                            'Project type': 'nunique'
                        }).round(2)
                        service_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users', 'Project Types']
                        service_analysis = service_analysis.reset_index()
                        
                        st.write("**🔧 Service Line Performance**")
                        st.dataframe(service_analysis, use_container_width=True)
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            fig_service_bar = px.bar(
                                service_analysis.head(10),
                                x='Service Line',
                                y='Total Hours',
                                title="🔧 Service Line Hours",
                                color='Total Hours',
                                color_continuous_scale='Plasma'
                            )
                            fig_service_bar.update_layout(xaxis_tickangle=45)
                            st.plotly_chart(fig_service_bar, use_container_width=True)
                        
                        with col2:
                            fig_service_bubble = px.scatter(
                                service_analysis,
                                x='Total Users',
                                y='Average Hours',
                                size='Total Hours',
                                hover_name='Service Line',
                                title="🔧 Service Line Efficiency Matrix",
                                color='Project Types',
                                color_continuous_scale='Cividis'
                            )
                            st.plotly_chart(fig_service_bubble, use_container_width=True)
                    
                    # Project Type Analysis
                    if 'Project type' in filtered_df.columns:
                        project_analysis = filtered_df.groupby('Project type').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        project_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users']
                        project_analysis = project_analysis.reset_index()
                        
                        st.write("**📋 Project Type Analysis**")
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            st.dataframe(project_analysis, use_container_width=True)
                        
                        with col4:
                            fig_project_sunburst = px.sunburst(
                                filtered_df.head(100),  # Limit for performance
                                path=['Project type', 'Service Line'] if 'Service Line' in filtered_df.columns else ['Project type'],
                                values='Total',
                                title="📋 Project Type Hierarchy"
                            )
                            st.plotly_chart(fig_project_sunburst, use_container_width=True)
                    
                    # Primary Role Analysis
                    if 'Primary Role' in filtered_df.columns:
                        role_analysis = filtered_df.groupby('Primary Role').agg({
                            'Total': ['sum', 'count', 'mean'],
                            'User': 'nunique'
                        }).round(2)
                        role_analysis.columns = ['Total Hours', 'Number of Records', 'Average Hours', 'Total Users']
                        role_analysis = role_analysis.reset_index()
                        
                        st.write("**👤 Primary Role Distribution**")
                        col5, col6 = st.columns(2)
                        
                        with col5:
                            st.dataframe(role_analysis, use_container_width=True)
                        
                        with col6:
                            fig_role_polar = px.bar_polar(
                                role_analysis.head(8),
                                r='Total Hours',
                                theta='Primary Role',
                                title="👤 Primary Role Hours (Polar)",
                                color='Total Hours',
                                color_continuous_scale='Rainbow'
                            )
                            st.plotly_chart(fig_role_polar, use_container_width=True)
                
                with tab5:
                    st.subheader("📈 Performance Metrics & KPIs")
                    
                    # Cross-functional analysis
                    if all(col in filtered_df.columns for col in ['Manager', 'Delivery Lead', 'Business Unit', 'Total']):
                        st.write("**🎯 Cross-Functional Performance Matrix**")
                        
                        # Create performance matrix
                        perf_matrix = filtered_df.groupby(['Manager', 'Business Unit']).agg({
                            'Total': 'sum',
                            'User': 'nunique',
                            'Delivery Lead': 'nunique'
                        }).reset_index()
                        perf_matrix.columns = ['Manager', 'Business Unit', 'Total Hours', 'Team Size', 'Delivery Leads']
                        
                        # Performance efficiency calculation
                        perf_matrix['Hours per Person'] = (perf_matrix['Total Hours'] / perf_matrix['Team Size']).round(2)
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.dataframe(perf_matrix, use_container_width=True)
                        
                        with col2:
                            fig_perf_3d = px.scatter_3d(
                                perf_matrix,
                                x='Team Size',
                                y='Total Hours',
                                z='Hours per Person',
                                color='Business Unit',
                                hover_name='Manager',
                                title="🎯 3D Performance Analysis",
                                size='Total Hours'
                            )
                            st.plotly_chart(fig_perf_3d, use_container_width=True)
                    
                    # Time-based performance metrics
                    if all(col in filtered_df.columns for col in ['Week starts on', 'User', 'Total', 'Type']):
                        st.write("**⏰ Time-Based Performance Trends**")
                        
                        # Weekly performance by user
                        weekly_user_perf = filtered_df.groupby(['Week starts on', 'User']).agg({
                            'Total': 'sum'
                        }).reset_index()
                        
                        # Top performers over time
                        top_users = filtered_df.groupby('User')['Total'].sum().nlargest(5).index
                        top_user_trends = weekly_user_perf[weekly_user_perf['User'].isin(top_users)]
                        
                        fig_trends = px.line(
                            top_user_trends,
                            x='Week starts on',
                            y='Total',
                            color='User',
                            title="⭐ Top 5 Performers - Weekly Trends",
                            markers=True
                        )
                        st.plotly_chart(fig_trends, use_container_width=True)
                    
                    # Efficiency Dashboard
                    if 'Total' in filtered_df.columns:
                        st.write("**⚡ Efficiency Dashboard**")
                        
                        # Key metrics
                        col1, col2, col3, col4 = st.columns(4)
                        
                        total_workforce = filtered_df['User'].nunique() if 'User' in filtered_df.columns else 0
                        total_hours = filtered_df['Total'].sum()
                        avg_hours_per_person = total_hours / total_workforce if total_workforce > 0 else 0
                        total_records = len(filtered_df)
                        
                        with col1:
                            st.metric("👥 Total Workforce", f"{total_workforce:,}")
                        with col2:
                            st.metric("⏰ Total Hours", f"{total_hours:,.1f}")
                        with col3:
                            st.metric("📊 Avg Hours/Person", f"{avg_hours_per_person:.1f}")
                        with col4:
                            st.metric("📝 Total Records", f"{total_records:,}")
                        
                        # Efficiency quadrant analysis
                        if all(col in filtered_df.columns for col in ['User', 'Total']):
                            user_stats = filtered_df.groupby('User').agg({
                                'Total': ['sum', 'count']
                            }).round(2)
                            user_stats.columns = ['Total Hours', 'Number of Entries']
                            user_stats = user_stats.reset_index()
                            
                            # Add quadrant classification
                            median_hours = user_stats['Total Hours'].median()
                            median_entries = user_stats['Number of Entries'].median()
                            
                            def classify_quadrant(row):
                                if row['Total Hours'] >= median_hours and row['Number of Entries'] >= median_entries:
                                    return "🌟 High Productivity"
                                elif row['Total Hours'] >= median_hours and row['Number of Entries'] < median_entries:
                                    return "🎯 Efficient"
                                elif row['Total Hours'] < median_hours and row['Number of Entries'] >= median_entries:
                                    return "⚡ Active"
                                else:
                                    return "💡 Development Opportunity"
                            
                            user_stats['Performance Quadrant'] = user_stats.apply(classify_quadrant, axis=1)
                            
                            fig_quadrant = px.scatter(
                                user_stats,
                                x='Number of Entries',
                                y='Total Hours',
                                color='Performance Quadrant',
                                hover_name='User',
                                title="🎯 User Performance Quadrant Analysis",
                                size='Total Hours'
                            )
                            
                            # Add quadrant lines
                            fig_quadrant.add_hline(y=median_hours, line_dash="dash", line_color="gray", annotation_text="Median Hours")
                            fig_quadrant.add_vline(x=median_entries, line_dash="dash", line_color="gray", annotation_text="Median Entries")
                            
                            st.plotly_chart(fig_quadrant, use_container_width=True)
                            
                            # Quadrant summary
                            quadrant_summary = user_stats['Performance Quadrant'].value_counts()
                            st.write("**📊 Performance Quadrant Summary:**")
                            for quadrant, count in quadrant_summary.items():
                                st.write(f"• **{quadrant}:** {count} users ({(count/len(user_stats)*100):.1f}%)")
                
                with tab6:
                    st.subheader("💳 Comprehensive Billing Type Analysis")
                    
                    if 'Billing type' in filtered_df.columns and 'Total' in filtered_df.columns:
                        # Create comprehensive billing type analysis
                        st.markdown("### 📊 Complete Billing Type Breakdown")
                        
                        # Main billing analysis with additional metrics
                        billing_comprehensive = filtered_df.groupby('Billing type').agg({
                            'Total': ['sum', 'count', 'mean', 'median', 'std', 'min', 'max'],
                            'User': ['nunique'],
                            'Week Number': 'nunique',
                            'Month': 'nunique'
                        }).round(2)
                        
                        # Flatten column names
                        billing_comprehensive.columns = [
                            'Total Hours', 'Number of Records', 'Average Hours', 'Median Hours', 
                            'Std Dev Hours', 'Min Hours', 'Max Hours', 'Unique Users', 
                            'Weeks Covered', 'Months Covered'
                        ]
                        billing_comprehensive = billing_comprehensive.reset_index()
                        
                        # Add calculated metrics
                        billing_comprehensive['Hours per User'] = (billing_comprehensive['Total Hours'] / billing_comprehensive['Unique Users']).round(2)
                        billing_comprehensive['Records per User'] = (billing_comprehensive['Number of Records'] / billing_comprehensive['Unique Users']).round(2)
                        billing_comprehensive['% of Total Hours'] = (billing_comprehensive['Total Hours'] / billing_comprehensive['Total Hours'].sum() * 100).round(2)
                        billing_comprehensive['Efficiency Score'] = (billing_comprehensive['Total Hours'] / billing_comprehensive['Number of Records']).round(2)
                        
                        # Display comprehensive table
                        st.write("**📋 Complete Billing Type Statistics**")
                        st.dataframe(billing_comprehensive, use_container_width=True, height=300)
                        
                        # Key insights section
                        st.markdown("### 🎯 Key Insights")
                        col1, col2, col3, col4 = st.columns(4)
                        
                        total_billing_types = len(billing_comprehensive)
                        highest_hours_type = billing_comprehensive.loc[billing_comprehensive['Total Hours'].idxmax(), 'Billing type']
                        most_users_type = billing_comprehensive.loc[billing_comprehensive['Unique Users'].idxmax(), 'Billing type']
                        highest_efficiency_type = billing_comprehensive.loc[billing_comprehensive['Efficiency Score'].idxmax(), 'Billing type']
                        
                        with col1:
                            st.metric("📊 Total Billing Types", total_billing_types)
                        with col2:
                            st.metric("🏆 Highest Hours Type", highest_hours_type)
                        with col3:
                            st.metric("👥 Most Users Type", most_users_type)
                        with col4:
                            st.metric("⚡ Most Efficient Type", highest_efficiency_type)
                        
                        # Advanced visualizations
                        st.markdown("### 📈 Advanced Billing Type Visualizations")
                        
                        # Row 1: Main distribution charts
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Enhanced pie chart with percentages
                            fig_pie_enhanced = px.pie(
                                billing_comprehensive,
                                values='Total Hours',
                                names='Billing type',
                                title="💰 Billing Type Distribution (Hours)",
                                color_discrete_sequence=px.colors.qualitative.Set3,
                                hover_data=['Unique Users', 'Average Hours']
                            )
                            fig_pie_enhanced.update_traces(
                                textposition='inside',
                                textinfo='percent+label',
                                hovertemplate='<b>%{label}</b><br>Hours: %{value}<br>Percentage: %{percent}<br>Users: %{customdata[0]}<br>Avg Hours: %{customdata[1]}<extra></extra>'
                            )
                            st.plotly_chart(fig_pie_enhanced, use_container_width=True)
                        
                        with col2:
                            # Horizontal bar chart with multiple metrics
                            fig_bar_multi = px.bar(
                                billing_comprehensive,
                                y='Billing type',
                                x='Total Hours',
                                title="📊 Total Hours by Billing Type",
                                color='Unique Users',
                                color_continuous_scale='Viridis',
                                orientation='h'
                            )
                            fig_bar_multi.update_layout(height=400)
                            st.plotly_chart(fig_bar_multi, use_container_width=True)
                        
                        # Row 2: Advanced analytics
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            # Efficiency vs Usage scatter plot
                            fig_scatter_eff = px.scatter(
                                billing_comprehensive,
                                x='Number of Records',
                                y='Average Hours',
                                size='Total Hours',
                                color='Billing type',
                                title="⚡ Efficiency Analysis: Records vs Average Hours",
                                hover_name='Billing type',
                                hover_data=['Unique Users', 'Efficiency Score']
                            )
                            st.plotly_chart(fig_scatter_eff, use_container_width=True)
                        
                        with col4:
                            # User engagement analysis
                            fig_bubble = px.scatter(
                                billing_comprehensive,
                                x='Unique Users',
                                y='Hours per User',
                                size='Total Hours',
                                color='% of Total Hours',
                                title="👥 User Engagement by Billing Type",
                                hover_name='Billing type',
                                color_continuous_scale='Plasma'
                            )
                            st.plotly_chart(fig_bubble, use_container_width=True)
                        
                        # Row 3: Distribution and range analysis
                        col5, col6 = st.columns(2)
                        
                        with col5:
                            # Box plot for hours distribution
                            if len(filtered_df) > 0:
                                fig_box = px.box(
                                    filtered_df,
                                    x='Billing type',
                                    y='Total',
                                    title="📦 Hours Distribution Range by Billing Type",
                                    color='Billing type'
                                )
                                fig_box.update_layout(xaxis_tickangle=45, showlegend=False)
                                st.plotly_chart(fig_box, use_container_width=True)
                        
                        with col6:
                            # Donut chart for user distribution
                            fig_donut = px.pie(
                                billing_comprehensive,
                                values='Unique Users',
                                names='Billing type',
                                title="👥 User Distribution by Billing Type",
                                hole=0.4,
                                color_discrete_sequence=px.colors.qualitative.Pastel
                            )
                            st.plotly_chart(fig_donut, use_container_width=True)
                        
                        # Full-width advanced charts
                        st.markdown("### 📊 Comprehensive Analysis Charts")
                        
                        # Waterfall chart simulation using bar chart
                        fig_waterfall = px.bar(
                            billing_comprehensive,
                            x='Billing type',
                            y='Total Hours',
                            title="🌊 Billing Type Hours Waterfall View",
                            color='% of Total Hours',
                            color_continuous_scale='RdYlGn',
                            text='Total Hours'
                        )
                        fig_waterfall.update_traces(texttemplate='%{text:.0f}', textposition='outside')
                        fig_waterfall.update_layout(xaxis_tickangle=45, height=500)
                        st.plotly_chart(fig_waterfall, use_container_width=True)
                        
                        # Radar chart for multi-dimensional analysis
                        if len(billing_comprehensive) <= 8:  # Limit for readability
                            # Normalize values for radar chart
                            metrics_for_radar = ['Total Hours', 'Unique Users', 'Average Hours', 'Efficiency Score']
                            radar_data = []
                            
                            for _, row in billing_comprehensive.iterrows():
                                values = []
                                for metric in metrics_for_radar:
                                    # Normalize to 0-100 scale
                                    max_val = billing_comprehensive[metric].max()
                                    min_val = billing_comprehensive[metric].min()
                                    normalized = ((row[metric] - min_val) / (max_val - min_val)) * 100 if max_val != min_val else 50
                                    values.append(normalized)
                                
                                radar_data.append({
                                    'Billing Type': row['Billing type'],
                                    'Total Hours (%)': values[0],
                                    'Unique Users (%)': values[1],
                                    'Average Hours (%)': values[2],
                                    'Efficiency Score (%)': values[3]
                                })
                            
                            # Create radar chart
                            fig_radar = go.Figure()
                            
                            for data in radar_data:
                                fig_radar.add_trace(go.Scatterpolar(
                                    r=[data['Total Hours (%)'], data['Unique Users (%)'], 
                                       data['Average Hours (%)'], data['Efficiency Score (%)'],
                                       data['Total Hours (%)']],  # Close the polygon
                                    theta=['Total Hours', 'Unique Users', 'Average Hours', 'Efficiency Score', 'Total Hours'],
                                    fill='toself',
                                    name=data['Billing Type'],
                                    opacity=0.6
                                ))
                            
                            fig_radar.update_layout(
                                polar=dict(
                                    radialaxis=dict(
                                        visible=True,
                                        range=[0, 100]
                                    )),
                                showlegend=True,
                                title="🎯 Multi-Dimensional Billing Type Comparison (Normalized %)",
                                height=600
                            )
                            st.plotly_chart(fig_radar, use_container_width=True)
                        
                        # Time-based analysis if week/month data available
                        if all(col in filtered_df.columns for col in ['Billing type', 'Week starts on', 'Total']):
                            st.markdown("### ⏰ Time-Based Billing Analysis")
                            
                            # Weekly trend by billing type
                            weekly_billing = filtered_df.groupby(['Week starts on', 'Billing type'])['Total'].sum().reset_index()
                            
                            fig_time_trend = px.line(
                                weekly_billing,
                                x='Week starts on',
                                y='Total',
                                color='Billing type',
                                title="📈 Weekly Billing Type Trends",
                                markers=True
                            )
                            fig_time_trend.update_layout(height=500)
                            st.plotly_chart(fig_time_trend, use_container_width=True)
                            
                            # Heatmap of billing type by week
                            billing_week_pivot = weekly_billing.pivot(index='Week starts on', columns='Billing type', values='Total').fillna(0)
                            
                            if not billing_week_pivot.empty:
                                fig_heatmap_time = px.imshow(
                                    billing_week_pivot.T,
                                    title="🔥 Billing Type Activity Heatmap by Week",
                                    labels=dict(x="Week", y="Billing Type", color="Hours"),
                                    color_continuous_scale='Blues'
                                )
                                fig_heatmap_time.update_layout(height=400)
                                st.plotly_chart(fig_heatmap_time, use_container_width=True)
                        
                        # Summary statistics table
                        st.markdown("### 📈 Statistical Summary")
                        
                        # Create summary statistics
                        summary_stats = {
                            'Metric': [
                                'Total Hours Across All Types',
                                'Average Hours per Billing Type',
                                'Most Common Billing Type (by records)',
                                'Highest Revenue Billing Type',
                                'Most Consistent Billing Type (lowest std dev)',
                                'Billing Type with Most Users'
                            ],
                            'Value': [
                                f"{billing_comprehensive['Total Hours'].sum():,.0f}",
                                f"{billing_comprehensive['Total Hours'].mean():.1f}",
                                billing_comprehensive.loc[billing_comprehensive['Number of Records'].idxmax(), 'Billing type'],
                                billing_comprehensive.loc[billing_comprehensive['Total Hours'].idxmax(), 'Billing type'],
                                billing_comprehensive.loc[billing_comprehensive['Std Dev Hours'].idxmin(), 'Billing type'],
                                billing_comprehensive.loc[billing_comprehensive['Unique Users'].idxmax(), 'Billing type']
                            ]
                        }
                        
                        summary_df = pd.DataFrame(summary_stats)
                        st.dataframe(summary_df, use_container_width=True, hide_index=True)
                        
                        # Download section for billing analysis
                        st.markdown("### 📥 Export Billing Analysis")
                        col_dl1, col_dl2 = st.columns(2)
                        
                        with col_dl1:
                            if st.button("📊 Download Billing Statistics CSV", key="billing_stats_upload"):
                                csv_billing = billing_comprehensive.to_csv(index=False)
                                st.download_button(
                                    label="Download Billing Statistics",
                                    data=csv_billing,
                                    file_name="billing_type_analysis_upload.csv",
                                    mime="text/csv"
                                )
                        
                        with col_dl2:
                            if st.button("📈 Download Summary Stats CSV", key="summary_stats_upload"):
                                csv_summary = summary_df.to_csv(index=False)
                                st.download_button(
                                    label="Download Summary Statistics",
                                    data=csv_summary,
                                    file_name="billing_summary_stats_upload.csv",
                                    mime="text/csv"
                                )
                    
                    else:
                        st.warning("⚠️ Billing type or Total columns not found in the data. Please ensure your data contains these columns for comprehensive billing analysis.")
                
        except Exception as e:
            st.error(f"❌ Error loading file: {str(e)}")

elif page == "📈 Billable/Non-Billable Analysis":
    st.markdown("**Employee-level utilization analysis grouped by month with billable/non-billable breakdown.**")
    
    # File uploader for analysis page
    uploaded_file_analysis = st.file_uploader(
        "📁 Choose an Excel file for Analysis",
        type=['xlsx', 'xls'],
        help="Select an Excel file for utilization analysis",
        key="analysis_uploader"
    )
    
    # If no file is uploaded, use the default Report.xlsx
    if uploaded_file_analysis is None:
        default_file = "Report.xlsx"
        if os.path.exists(default_file):
            st.info(f"📁 No file uploaded. Loading default file: {default_file}")
            
            try:
                # Load the default Excel file
                excel_file = pd.ExcelFile(default_file)
                sheet_names = excel_file.sheet_names
                
                # Sheet selection
                if len(sheet_names) > 1:
                    selected_sheet_analysis = st.selectbox("📋 Select Sheet for Analysis:", sheet_names, key="analysis_sheet")
                else:
                    selected_sheet_analysis = sheet_names[0]
                    st.write(f"**Sheet:** {selected_sheet_analysis}")
                
                # Load data from selected sheet
                df_analysis = load_and_process_data("default", selected_sheet_analysis)
                
                if df_analysis is not None:
                    # Apply cascading filters for analysis
                    filtered_df_analysis = create_cascading_filters(df_analysis, "_analysis_default")
                    
                    # Create utilization analysis using filtered data
                    utilization_df = create_utilization_analysis(filtered_df_analysis)
                    
                    if utilization_df is not None:
                        st.header("📈 Employee Utilization Analysis")
                        
                        # Display summary metrics
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            total_employees = utilization_df['User'].nunique()
                            st.metric("Total Employees", total_employees)
                        
                        with col2:
                            avg_utilization = utilization_df['Utilization %'].mean()
                            st.metric("Avg Utilization %", f"{avg_utilization:.1f}%")
                        
                        with col3:
                            total_billable_hours = utilization_df['Billable Hours'].sum()
                            st.metric("Total Billable Hours", f"{total_billable_hours:,.0f}")
                        
                        with col4:
                            total_logged_hours = utilization_df['Total Logged Hours'].sum()
                            st.metric("Total Logged Hours", f"{total_logged_hours:,.0f}")
                        
                        # Display the utilization table
                        st.subheader("📊 Utilization Details")
                        st.dataframe(
                            utilization_df,
                            use_container_width=True,
                            height=400
                        )
                        
                        # Enhanced Visualizations
                        if not utilization_df.empty:
                            st.subheader("📈 Comprehensive Utilization Analytics")
                            
                            # Create multiple visualization columns
                            col_viz1, col_viz2 = st.columns(2)
                            
                            with col_viz1:
                                # Bar chart by employee utilization
                                avg_util_by_user = utilization_df.groupby('User')['Utilization %'].mean().reset_index()
                                avg_util_by_user = avg_util_by_user.sort_values('Utilization %', ascending=False)
                                
                                fig_util = px.bar(
                                    avg_util_by_user,
                                    x='User',
                                    y='Utilization %',
                                    title="📊 Average Utilization % by Employee",
                                    labels={'Utilization %': 'Utilization %', 'User': 'Employee'},
                                    color='Utilization %',
                                    color_continuous_scale='RdYlGn'
                                )
                                fig_util.update_layout(xaxis_tickangle=45, height=500)
                                st.plotly_chart(fig_util, use_container_width=True)
                            
                            with col_viz2:
                                # Scatter plot: Billable vs Total hours
                                fig_scatter = px.scatter(
                                    utilization_df,
                                    x='Total Logged Hours',
                                    y='Billable Hours',
                                    size='Utilization %',
                                    color='Utilization %',
                                    hover_data=['User', 'Month'],
                                    title="💡 Billable vs Total Hours (Size = Utilization %)",
                                    color_continuous_scale='Viridis'
                                )
                                fig_scatter.update_layout(height=500)
                                st.plotly_chart(fig_scatter, use_container_width=True)
                            
                            # Full width visualizations
                            st.subheader("🔍 Detailed Analysis Charts")
                            
                            # Monthly utilization trend
                            if 'Month' in utilization_df.columns:
                                month_util = utilization_df.groupby('Month').agg({
                                    'Utilization %': 'mean',
                                    'Total Logged Hours': 'sum',
                                    'Billable Hours': 'sum'
                                }).reset_index()
                                
                                fig_month_trend = px.line(
                                    month_util,
                                    x='Month',
                                    y='Utilization %',
                                    title="📅 Monthly Average Utilization Trend",
                                    markers=True,
                                    labels={'Utilization %': 'Average Utilization %'}
                                )
                                fig_month_trend.update_traces(line_color='#FF6B6B', marker_color='#FF6B6B', line_width=3, marker_size=10)
                                fig_month_trend.update_layout(height=400)
                                st.plotly_chart(fig_month_trend, use_container_width=True)
                            
                            # Utilization distribution charts
                            col_dist1, col_dist2 = st.columns(2)
                            
                            with col_dist1:
                                # Utilization distribution histogram
                                fig_hist = px.histogram(
                                    utilization_df,
                                    x='Utilization %',
                                    nbins=20,
                                    title="📊 Utilization % Distribution",
                                    labels={'Utilization %': 'Utilization %', 'count': 'Number of Records'},
                                    color_discrete_sequence=['#4ECDC4']
                                )
                                st.plotly_chart(fig_hist, use_container_width=True)
                            
                            with col_dist2:
                                # Hours comparison chart
                                hours_comparison = utilization_df[['User', 'Total Logged Hours', 'Billable Hours']].head(10)
                                hours_comparison_melted = hours_comparison.melt(
                                    id_vars=['User'],
                                    value_vars=['Total Logged Hours', 'Billable Hours'],
                                    var_name='Hour Type',
                                    value_name='Hours'
                                )
                                
                                fig_comparison = px.bar(
                                    hours_comparison_melted,
                                    x='User',
                                    y='Hours',
                                    color='Hour Type',
                                    title="⚖️ Total vs Billable Hours (Top 10 Users)",
                                    barmode='group'
                                )
                                fig_comparison.update_layout(xaxis_tickangle=45)
                                st.plotly_chart(fig_comparison, use_container_width=True)
                            
                            # Performance quadrant analysis
                            st.subheader("🎯 Performance Quadrant Analysis")
                            
                            # Calculate averages for quadrant lines
                            avg_utilization = utilization_df['Utilization %'].mean()
                            avg_total_hours = utilization_df['Total Logged Hours'].mean()
                            
                            fig_quadrant = px.scatter(
                                utilization_df,
                                x='Total Logged Hours',
                                y='Utilization %',
                                hover_data=['User', 'Month', 'Billable Hours'],
                                title=f"🔍 Performance Quadrants (Avg Util: {avg_utilization:.1f}%, Avg Hours: {avg_total_hours:.1f})",
                                color='Utilization %',
                                size='Billable Hours',
                                color_continuous_scale='RdYlGn'
                            )
                            
                            # Add quadrant lines
                            fig_quadrant.add_hline(y=avg_utilization, line_dash="dash", line_color="red", 
                                                 annotation_text="Avg Utilization")
                            fig_quadrant.add_vline(x=avg_total_hours, line_dash="dash", line_color="red", 
                                                 annotation_text="Avg Hours")
                            
                            # Add quadrant labels
                            fig_quadrant.add_annotation(x=avg_total_hours*1.5, y=avg_utilization*1.2, 
                                                      text="High Hours<br>High Utilization", showarrow=False, 
                                                      bgcolor="lightgreen", opacity=0.7)
                            fig_quadrant.add_annotation(x=avg_total_hours*0.5, y=avg_utilization*1.2, 
                                                      text="Low Hours<br>High Utilization", showarrow=False, 
                                                      bgcolor="yellow", opacity=0.7)
                            fig_quadrant.add_annotation(x=avg_total_hours*1.5, y=avg_utilization*0.8, 
                                                      text="High Hours<br>Low Utilization", showarrow=False, 
                                                      bgcolor="orange", opacity=0.7)
                            fig_quadrant.add_annotation(x=avg_total_hours*0.5, y=avg_utilization*0.8, 
                                                      text="Low Hours<br>Low Utilization", showarrow=False, 
                                                      bgcolor="lightcoral", opacity=0.7)
                            
                            fig_quadrant.update_layout(height=500)
                            st.plotly_chart(fig_quadrant, use_container_width=True)
                            
                            # Summary insights
                            st.subheader("🎯 Key Insights")
                            
                            col_insight1, col_insight2, col_insight3 = st.columns(3)
                            
                            with col_insight1:
                                high_performers = utilization_df[utilization_df['Utilization %'] >= avg_utilization]
                                st.metric("🏆 High Performers", f"{len(high_performers)} users", 
                                        f"{(len(high_performers)/len(utilization_df)*100):.1f}% of total")
                            
                            with col_insight2:
                                top_util_user = utilization_df.loc[utilization_df['Utilization %'].idxmax()]
                                st.metric("👑 Top Utilization", f"{top_util_user['Utilization %']:.1f}%", 
                                        f"User: {top_util_user['User']}")
                            
                            with col_insight3:
                                low_performers = utilization_df[utilization_df['Utilization %'] < avg_utilization * 0.8]
                                st.metric("⚠️ Below 80% Avg", f"{len(low_performers)} users", 
                                        f"{(len(low_performers)/len(utilization_df)*100):.1f}% of total")
                        
                        # Download button for analysis
                        if st.button("📥 Download Utilization Analysis as CSV"):
                            csv = utilization_df.to_csv(index=False)
                            st.download_button(
                                label="Download Analysis CSV",
                                data=csv,
                                file_name="utilization_analysis.csv",
                                mime="text/csv"
                            )
                
            except Exception as e:
                st.error(f"❌ Error loading default file for analysis: {str(e)}")
        else:
            st.warning(f"⚠️ Default file '{default_file}' not found. Please upload an Excel file.")
    
    else:
        # Handle uploaded file for analysis
        try:
            # Load the uploaded Excel file
            excel_file = pd.ExcelFile(uploaded_file_analysis)
            sheet_names = excel_file.sheet_names
            
            # Sheet selection
            if len(sheet_names) > 1:
                selected_sheet_analysis = st.selectbox("📋 Select Sheet for Analysis:", sheet_names, key="analysis_sheet_upload")
            else:
                selected_sheet_analysis = sheet_names[0]
                st.write(f"**Sheet:** {selected_sheet_analysis}")
            
            # Load data from selected sheet
            df_analysis = load_and_process_data(uploaded_file_analysis, selected_sheet_analysis)
            
            if df_analysis is not None:
                # Apply cascading filters for analysis (uploaded file)
                filtered_df_analysis = create_cascading_filters(df_analysis, "_analysis_upload")
                
                # Create utilization analysis using filtered data
                utilization_df = create_utilization_analysis(filtered_df_analysis)
                
                if utilization_df is not None:
                    st.header("📈 Employee Utilization Analysis")
                    
                    # Display summary metrics
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        total_employees = utilization_df['User'].nunique()
                        st.metric("Total Employees", total_employees)
                    
                    with col2:
                        avg_utilization = utilization_df['Utilization %'].mean()
                        st.metric("Avg Utilization %", f"{avg_utilization:.1f}%")
                    
                    with col3:
                        total_billable_hours = utilization_df['Billable Hours'].sum()
                        st.metric("Total Billable Hours", f"{total_billable_hours:,.0f}")
                    
                    with col4:
                        total_logged_hours = utilization_df['Total Logged Hours'].sum()
                        st.metric("Total Logged Hours", f"{total_logged_hours:,.0f}")
                    
                    # Display the utilization table
                    st.subheader("📊 Utilization Details")
                    st.dataframe(
                        utilization_df,
                        use_container_width=True,
                        height=400
                    )
                    
                    # Enhanced Visualizations (same as default file)
                    if not utilization_df.empty:
                        st.subheader("📈 Comprehensive Utilization Analytics")
                        
                        # Create multiple visualization columns
                        col_viz1, col_viz2 = st.columns(2)
                        
                        with col_viz1:
                            # Bar chart by employee utilization
                            avg_util_by_user = utilization_df.groupby('User')['Utilization %'].mean().reset_index()
                            avg_util_by_user = avg_util_by_user.sort_values('Utilization %', ascending=False)
                            
                            fig_util = px.bar(
                                avg_util_by_user,
                                x='User',
                                y='Utilization %',
                                title="📊 Average Utilization % by Employee",
                                labels={'Utilization %': 'Utilization %', 'User': 'Employee'},
                                color='Utilization %',
                                color_continuous_scale='RdYlGn'
                            )
                            fig_util.update_layout(xaxis_tickangle=45, height=500)
                            st.plotly_chart(fig_util, use_container_width=True)
                        
                        with col_viz2:
                            # Scatter plot: Billable vs Total hours
                            fig_scatter = px.scatter(
                                utilization_df,
                                x='Total Logged Hours',
                                y='Billable Hours',
                                size='Utilization %',
                                color='Utilization %',
                                hover_data=['User', 'Month'],
                                title="💡 Billable vs Total Hours (Size = Utilization %)",
                                color_continuous_scale='Viridis'
                            )
                            fig_scatter.update_layout(height=500)
                            st.plotly_chart(fig_scatter, use_container_width=True)
                        
                        # Performance quadrant analysis
                        st.subheader("🎯 Performance Quadrant Analysis")
                        
                        # Calculate averages for quadrant lines
                        avg_utilization = utilization_df['Utilization %'].mean()
                        avg_total_hours = utilization_df['Total Logged Hours'].mean()
                        
                        fig_quadrant = px.scatter(
                            utilization_df,
                            x='Total Logged Hours',
                            y='Utilization %',
                            hover_data=['User', 'Month', 'Billable Hours'],
                            title=f"🔍 Performance Quadrants (Avg Util: {avg_utilization:.1f}%, Avg Hours: {avg_total_hours:.1f})",
                            color='Utilization %',
                            size='Billable Hours',
                            color_continuous_scale='RdYlGn'
                        )
                        
                        # Add quadrant lines
                        fig_quadrant.add_hline(y=avg_utilization, line_dash="dash", line_color="red", 
                                             annotation_text="Avg Utilization")
                        fig_quadrant.add_vline(x=avg_total_hours, line_dash="dash", line_color="red", 
                                             annotation_text="Avg Hours")
                        
                        fig_quadrant.update_layout(height=500)
                        st.plotly_chart(fig_quadrant, use_container_width=True)
                    
                    # Download button for analysis
                    if st.button("📥 Download Utilization Analysis as CSV", key="download_analysis_upload2"):
                        csv = utilization_df.to_csv(index=False)
                        st.download_button(
                            label="Download Analysis CSV",
                            data=csv,
                            file_name="utilization_analysis.csv",
                            mime="text/csv"
                        )
                
        except Exception as e:
            st.error(f"❌ Error loading file for analysis: {str(e)}")

elif page == "💳 Billing Type Analysis":
    st.markdown("**Comprehensive billing type analysis with detailed statistics, advanced visualizations, and actionable insights.**")
    
    # File uploader for billing type analysis page
    uploaded_file_billing = st.file_uploader(
        "📁 Choose an Excel file for Billing Type Analysis",
        type=['xlsx', 'xls'],
        help="Select an Excel file for comprehensive billing type analysis",
        key="billing_uploader"
    )
    
    # If no file is uploaded, use the default Report.xlsx
    if uploaded_file_billing is None:
        default_file = "Report.xlsx"
        if os.path.exists(default_file):
            st.info(f"📁 No file uploaded. Loading default file: {default_file}")
            
            try:
                # Load the default Excel file
                excel_file = pd.ExcelFile(default_file)
                sheet_names = excel_file.sheet_names
                
                # Sheet selection
                if len(sheet_names) > 1:
                    selected_sheet_billing = st.selectbox("📋 Select Sheet for Billing Analysis:", sheet_names, key="billing_sheet")
                else:
                    selected_sheet_billing = sheet_names[0]
                    st.write(f"**Sheet:** {selected_sheet_billing}")
                
                # Load data from selected sheet
                df_billing = load_and_process_data("default", selected_sheet_billing)
                
                if df_billing is not None:
                    # Apply cascading filters for billing analysis
                    filtered_df_billing = create_cascading_filters(df_billing, "_billing_analysis")
                    
                    # Main content area for billing analysis
                    st.header("💳 Comprehensive Billing Type Analysis")
                    
                    # Show row count
                    total_rows_billing = len(df_billing)
                    filtered_rows_billing = len(filtered_df_billing)
                    st.write(f"**Total Records:** {total_rows_billing:,} | **Filtered Records:** {filtered_rows_billing:,}")
                    
                    # Check if billing type data is available
                    if 'Billing type' in filtered_df_billing.columns and 'Total' in filtered_df_billing.columns:
                        
                        # === EXECUTIVE SUMMARY SECTION ===
                        st.markdown("---")
                        st.subheader("📊 Executive Summary")
                        
                        # Create comprehensive billing type analysis for management insights
                        agg_dict = {
                            'Total': ['sum', 'count', 'mean'],
                            'User': ['nunique'],
                        }
                        
                        # Add optional columns only if they exist
                        if 'Week Number' in filtered_df_billing.columns:
                            agg_dict['Week Number'] = 'nunique'
                        if 'Month' in filtered_df_billing.columns:
                            agg_dict['Month'] = 'nunique'
                        
                        billing_comprehensive = filtered_df_billing.groupby('Billing type').agg(agg_dict).round(2)
                        
                        # Flatten column names for management insights
                        if 'Month' in filtered_df_billing.columns and 'Week Number' in filtered_df_billing.columns:
                            billing_comprehensive.columns = [
                                'Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Active Users', 
                                'Active Weeks', 'Active Months'
                            ]
                        elif 'Week Number' in filtered_df_billing.columns:
                            billing_comprehensive.columns = [
                                'Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Active Users', 
                                'Active Weeks'
                            ]
                        else:
                            billing_comprehensive.columns = [
                                'Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Active Users'
                            ]
                        billing_comprehensive = billing_comprehensive.reset_index()
                        
                        # Add management-focused calculated metrics
                        billing_comprehensive['Hours per User'] = (billing_comprehensive['Total Hours'] / billing_comprehensive['Active Users']).round(1)
                        billing_comprehensive['% of Total Business'] = (billing_comprehensive['Total Hours'] / billing_comprehensive['Total Hours'].sum() * 100).round(1)
                        billing_comprehensive['User Productivity'] = (billing_comprehensive['Total Hours'] / billing_comprehensive['Total Entries']).round(1)
                        billing_comprehensive['Business Priority'] = billing_comprehensive['% of Total Business'].apply(
                            lambda x: '🔴 High Priority' if x >= 25 else '🟡 Medium Priority' if x >= 10 else '🟢 Low Priority'
                        )
                        billing_comprehensive['Resource Allocation'] = billing_comprehensive['Active Users'].apply(
                            lambda x: '👥 High Resources' if x >= 10 else '👤 Medium Resources' if x >= 5 else '👤 Low Resources'
                        )
                        
                        # Add Activity Level based on available data
                        if 'Active Weeks' in billing_comprehensive.columns:
                            billing_comprehensive['Activity Level'] = billing_comprehensive['Active Weeks'].apply(
                                lambda x: '📈 Ongoing' if x >= 4 else '📊 Regular' if x >= 2 else '📉 Sporadic'
                            )
                        else:
                            # Use Total Entries as a proxy for activity level
                            billing_comprehensive['Activity Level'] = billing_comprehensive['Total Entries'].apply(
                                lambda x: '📈 Ongoing' if x >= 100 else '📊 Regular' if x >= 20 else '📉 Sporadic'
                            )
                        
                        # Create a management-focused summary table
                        management_summary = billing_comprehensive[[
                            'Billing type', 'Total Hours', '% of Total Business', 'Active Users', 
                            'Hours per User', 'Business Priority', 'Resource Allocation', 'Activity Level'
                        ]].sort_values('Total Hours', ascending=False)
                        
                        # Key metrics dashboard
                        col1, col2, col3, col4, col5 = st.columns(5)
                        
                        total_billing_types = len(management_summary)
                        total_hours_all = management_summary['Total Hours'].sum()
                        avg_productivity = management_summary['Hours per User'].mean()
                        total_users_all = management_summary['Active Users'].sum()
                        most_productive_type = management_summary.iloc[0]['Billing type']  # First row is highest due to sorting
                        
                        with col1:
                            st.metric("📊 Billing Categories", total_billing_types)
                        with col2:
                            st.metric("⏰ Total Business Hours", f"{total_hours_all:,.0f}")
                        with col3:
                            st.metric("📈 Avg Productivity", f"{avg_productivity:.1f} hrs/user")
                        with col4:
                            st.metric("👥 Total Workforce", f"{total_users_all:,}")
                        with col5:
                            st.metric("🏆 Top Category", most_productive_type[:10] + "..." if len(most_productive_type) > 10 else most_productive_type)
                        
                        # === MANAGEMENT INSIGHTS TABLE ===
                        st.markdown("---")
                        st.subheader("📋 Management Dashboard - Billing Type Performance")
                        
                        # Enhanced table with management styling
                        st.dataframe(
                            management_summary.style.format({
                                'Total Hours': '{:,.0f}',
                                '% of Total Business': '{:.1f}%',
                                'Hours per User': '{:.1f}',
                                'Active Users': '{:,.0f}'
                            }).background_gradient(subset=['Total Hours', '% of Total Business'], cmap='Blues'),
                            use_container_width=True,
                            height=400
                        )
                        
                        # === DISTRIBUTION VISUALIZATIONS ===
                        st.markdown("---")
                        st.subheader("📈 Business Distribution Analysis")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Enhanced pie chart for management
                            fig_pie_main = px.pie(
                                management_summary,
                                values='Total Hours',
                                names='Billing type',
                                title="💰 Business Hours Distribution by Billing Type",
                                color_discrete_sequence=px.colors.qualitative.Set3,
                                hover_data=['Active Users', 'Hours per User']
                            )
                            fig_pie_main.update_traces(
                                textposition='auto',
                                textinfo='percent+label',
                                hovertemplate='<b>%{label}</b><br>Hours: %{value:,.0f}<br>Percentage: %{percent}<br>Active Users: %{customdata[0]}<br>Productivity: %{customdata[1]:.1f} hrs/user<extra></extra>'
                            )
                            fig_pie_main.update_layout(height=500)
                            st.plotly_chart(fig_pie_main, use_container_width=True)
                        
                        with col2:
                            # Business priority horizontal bar chart
                            fig_bar_main = px.bar(
                                management_summary.sort_values('Total Hours', ascending=True),
                                y='Billing type',
                                x='Total Hours',
                                title="📊 Business Volume by Billing Type",
                                color='% of Total Business',
                                color_continuous_scale='Viridis',
                                orientation='h',
                                text='Total Hours'
                            )
                            fig_bar_main.update_traces(texttemplate='%{text:,.0f}', textposition='auto')
                            fig_bar_main.update_layout(height=500)
                            st.plotly_chart(fig_bar_main, use_container_width=True)
                        
                        # === MANAGEMENT ANALYTICS ===
                        st.markdown("---")
                        st.subheader("⚡ Resource Allocation & Performance Analytics")
                        
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            # Resource allocation vs business impact
                            fig_resource = px.scatter(
                                management_summary,
                                x='Active Users',
                                y='% of Total Business',
                                size='Total Hours',
                                color='Hours per User',
                                hover_name='Billing type',
                                title="⚡ Resource Allocation vs Business Impact",
                                color_continuous_scale='RdYlGn',
                                hover_data=['Business Priority', 'Activity Level']
                            )
                            fig_resource.update_layout(height=500)
                            fig_resource.add_hline(y=management_summary['% of Total Business'].mean(), 
                                                 line_dash="dash", line_color="red", 
                                                 annotation_text="Avg Business Impact")
                            fig_resource.add_vline(x=management_summary['Active Users'].mean(), 
                                                 line_dash="dash", line_color="red", 
                                                 annotation_text="Avg Resources")
                            st.plotly_chart(fig_resource, use_container_width=True)
                        
                        with col4:
                            # Productivity analysis
                            fig_productivity = px.scatter(
                                management_summary,
                                x='Hours per User',
                                y='% of Total Business',
                                size='Active Users',
                                color='Billing type',
                                hover_name='Billing type',
                                title="👥 User Productivity vs Business Contribution",
                                hover_data=['Resource Allocation', 'Business Priority']
                            )
                            fig_productivity.update_layout(height=500)
                            st.plotly_chart(fig_productivity, use_container_width=True)
                        
                        # === BUSINESS PRIORITIES & ACTIONABLE INSIGHTS ===
                        st.markdown("---")
                        st.subheader("🎯 Business Priorities & Management Action Items")
                        
                        # Priority breakdown
                        col_priority1, col_priority2, col_priority3 = st.columns(3)
                        
                        high_priority = management_summary[management_summary['Business Priority'] == '🔴 High Priority']
                        medium_priority = management_summary[management_summary['Business Priority'] == '🟡 Medium Priority']
                        low_priority = management_summary[management_summary['Business Priority'] == '🟢 Low Priority']
                        
                        with col_priority1:
                            st.markdown("#### 🔴 **High Priority Categories**")
                            st.caption("≥25% of total business - Requires immediate attention")
                            if not high_priority.empty:
                                for _, row in high_priority.iterrows():
                                    st.write(f"• **{row['Billing type']}**")
                                    st.write(f"  - {row['% of Total Business']:.1f}% of business")
                                    st.write(f"  - {row['Active Users']} users allocated")
                                    st.write(f"  - {row['Hours per User']:.1f} hrs/user productivity")
                            else:
                                st.info("No high priority categories identified")
                        
                        with col_priority2:
                            st.markdown("#### 🟡 **Medium Priority Categories**")
                            st.caption("10-25% of total business - Monitor closely")
                            if not medium_priority.empty:
                                for _, row in medium_priority.iterrows():
                                    st.write(f"• **{row['Billing type']}**")
                                    st.write(f"  - {row['% of Total Business']:.1f}% of business")
                                    st.write(f"  - {row['Active Users']} users allocated")
                                    st.write(f"  - {row['Hours per User']:.1f} hrs/user productivity")
                            else:
                                st.info("No medium priority categories identified")
                        
                        with col_priority3:
                            st.markdown("#### 🟢 **Low Priority Categories**")
                            st.caption("<10% of total business - Optimization opportunities")
                            if not low_priority.empty:
                                for _, row in low_priority.iterrows():
                                    st.write(f"• **{row['Billing type']}**")
                                    st.write(f"  - {row['% of Total Business']:.1f}% of business")
                                    st.write(f"  - {row['Active Users']} users allocated")
                                    st.write(f"  - {row['Hours per User']:.1f} hrs/user productivity")
                            else:
                                st.info("No low priority categories identified")
                        
                        # Management recommendations
                        st.markdown("#### 💼 **Management Recommendations**")
                        
                        rec_col1, rec_col2 = st.columns(2)
                        
                        with rec_col1:
                            st.markdown("##### 🎯 **Resource Optimization**")
                            
                            # Find over/under resourced areas
                            avg_hours_per_user = management_summary['Hours per User'].mean()
                            high_productivity_types = management_summary[management_summary['Hours per User'] > avg_hours_per_user * 1.2]
                            low_productivity_types = management_summary[management_summary['Hours per User'] < avg_hours_per_user * 0.8]
                            
                            if not high_productivity_types.empty:
                                st.success("**High Productivity Areas:**")
                                for _, row in high_productivity_types.head(3).iterrows():
                                    st.write(f"✅ {row['Billing type']}: {row['Hours per User']:.1f} hrs/user")
                            
                            if not low_productivity_types.empty:
                                st.warning("**Areas Needing Attention:**")
                                for _, row in low_productivity_types.head(3).iterrows():
                                    st.write(f"⚠️ {row['Billing type']}: {row['Hours per User']:.1f} hrs/user")
                        
                        with rec_col2:
                            st.markdown("##### 📈 **Business Focus Areas**")
                            
                            # Business impact recommendations
                            top_revenue_drivers = management_summary.head(3)
                            underutilized_areas = management_summary[
                                (management_summary['% of Total Business'] < 5) & 
                                (management_summary['Active Users'] >= 3)
                            ]
                            
                            st.info("**Top Revenue Drivers:**")
                            for _, row in top_revenue_drivers.iterrows():
                                st.write(f"💰 {row['Billing type']}: {row['% of Total Business']:.1f}% of business")
                            
                            if not underutilized_areas.empty:
                                st.warning("**Potential Underutilized Areas:**")
                                for _, row in underutilized_areas.head(2).iterrows():
                                    st.write(f"🔍 {row['Billing type']}: {row['Active Users']} users, {row['% of Total Business']:.1f}% business")
                        
                        # === DISTRIBUTION PATTERNS ===
                        st.markdown("---")
                        st.subheader("📦 Distribution Patterns & Ranges")
                        
                        col5, col6 = st.columns(2)
                        
                        with col5:
                            # Box plot for detailed distribution
                            if len(filtered_df_billing) > 0:
                                fig_box_detailed = px.box(
                                    filtered_df_billing,
                                    x='Billing type',
                                    y='Total',
                                    title="📦 Hours Distribution Range by Billing Type",
                                    color='Billing type',
                                    hover_data=['User'] if 'User' in filtered_df_billing.columns else None
                                )
                                fig_box_detailed.update_layout(xaxis_tickangle=45, showlegend=False, height=500)
                                st.plotly_chart(fig_box_detailed, use_container_width=True)
                        
                        with col6:
                            # Violin plot for distribution shape
                            if len(filtered_df_billing) > 0:
                                fig_violin = px.violin(
                                    filtered_df_billing,
                                    x='Billing type',
                                    y='Total',
                                    title="🎻 Distribution Shape Analysis",
                                    color='Billing type',
                                    box=True
                                )
                                fig_violin.update_layout(xaxis_tickangle=45, showlegend=False, height=500)
                                st.plotly_chart(fig_violin, use_container_width=True)
                        
                        # === ADVANCED ANALYTICS ===
                        st.markdown("---")
                        st.subheader("🎯 Advanced Analytics")
                        
                        # Full-width waterfall chart
                        fig_waterfall = px.bar(
                            management_summary.sort_values('Total Hours', ascending=False),
                            x='Billing type',
                            y='Total Hours',
                            title="🌊 Billing Type Contribution Waterfall",
                            color='% of Total Business',
                            color_continuous_scale='RdYlGn',
                            text='Total Hours'
                        )
                        fig_waterfall.update_traces(texttemplate='%{text:,.0f}', textposition='outside')
                        fig_waterfall.update_layout(xaxis_tickangle=45, height=600)
                        st.plotly_chart(fig_waterfall, use_container_width=True)
                        
                        # Radar chart for multi-dimensional comparison
                        if len(management_summary) <= 8:  # Limit for readability
                            st.markdown("#### 🎯 Multi-Dimensional Comparison")
                            
                            # Normalize values for radar chart
                            metrics_radar = ['Total Hours', 'Active Users', 'Hours per User', '% of Total Business']
                            radar_data = []
                            
                            for _, row in management_summary.iterrows():
                                values = []
                                for metric in metrics_radar:
                                    max_val = management_summary[metric].max()
                                    min_val = management_summary[metric].min()
                                    normalized = ((row[metric] - min_val) / (max_val - min_val)) * 100 if max_val != min_val else 50
                                    values.append(normalized)
                                
                                radar_data.append({
                                    'Billing Type': row['Billing type'],
                                    'Business Volume (%)': values[0],
                                    'Team Size (%)': values[1],
                                    'Productivity (%)': values[2],
                                    'Market Share (%)': values[3]
                                })
                            
                            # Create radar chart
                            fig_radar_billing = go.Figure()
                            
                            colors = px.colors.qualitative.Set3
                            for i, data in enumerate(radar_data):
                                fig_radar_billing.add_trace(go.Scatterpolar(
                                    r=[data['Business Volume (%)'], data['Team Size (%)'], 
                                       data['Productivity (%)'], data['Market Share (%)'],
                                       data['Business Volume (%)']],
                                    theta=['Business Volume', 'Team Size', 'Productivity', 'Market Share', 'Business Volume'],
                                    fill='toself',
                                    name=data['Billing Type'],
                                    opacity=0.7,
                                    line_color=colors[i % len(colors)]
                                ))
                            
                            fig_radar_billing.update_layout(
                                polar=dict(
                                    radialaxis=dict(
                                        visible=True,
                                        range=[0, 100],
                                        ticksuffix='%'
                                    )),
                                showlegend=True,
                                title="🎯 Multi-Dimensional Business Intelligence Comparison (Normalized %)",
                                height=700,
                                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                            )
                            st.plotly_chart(fig_radar_billing, use_container_width=True)
                        
                        # === TIME-BASED ANALYSIS ===
                        if all(col in filtered_df_billing.columns for col in ['Billing type', 'Week starts on', 'Total']):
                            st.markdown("---")
                            st.subheader("⏰ Time-Based Billing Analysis")
                            
                            # Weekly trends
                            weekly_billing_data = filtered_df_billing.groupby(['Week starts on', 'Billing type'])['Total'].sum().reset_index()
                            
                            fig_time_trends = px.line(
                                weekly_billing_data,
                                x='Week starts on',
                                y='Total',
                                color='Billing type',
                                title="📈 Weekly Billing Type Trends Over Time",
                                markers=True,
                                hover_data=['Billing type']
                            )
                            fig_time_trends.update_layout(height=600, hovermode='x unified')
                            st.plotly_chart(fig_time_trends, use_container_width=True)
                            
                            # Time-based heatmap
                            billing_time_pivot = weekly_billing_data.pivot(index='Week starts on', columns='Billing type', values='Total').fillna(0)
                            
                            if not billing_time_pivot.empty and len(billing_time_pivot) > 1:
                                fig_time_heatmap = px.imshow(
                                    billing_time_pivot.T,
                                    title="🔥 Billing Type Activity Heatmap Over Time",
                                    labels=dict(x="Week", y="Billing Type", color="Hours"),
                                    color_continuous_scale='Blues',
                                    aspect='auto'
                                )
                                fig_time_heatmap.update_layout(height=500)
                                st.plotly_chart(fig_time_heatmap, use_container_width=True)
                        
                        # === EXECUTIVE SUMMARY & INSIGHTS ===
                        st.markdown("---")
                        st.subheader("💡 Executive Summary & Business Insights")
                        
                        # Generate business insights
                        insights_col1, insights_col2 = st.columns(2)
                        
                        with insights_col1:
                            st.markdown("#### 🔍 **Business Performance Overview**")
                            
                            top_category = management_summary.iloc[0]  # Highest volume due to sorting
                            most_productive_category = management_summary.loc[management_summary['Hours per User'].idxmax()]
                            highest_resource_category = management_summary.loc[management_summary['Active Users'].idxmax()]
                            
                            st.write(f"• **Primary Revenue Driver:** {top_category['Billing type']} generating {top_category['% of Total Business']:.1f}% of total business")
                            st.write(f"• **Most Productive Category:** {most_productive_category['Billing type']} with {most_productive_category['Hours per User']:.1f} hours per user")
                            st.write(f"• **Largest Team Allocation:** {highest_resource_category['Billing type']} with {highest_resource_category['Active Users']} active users")
                            st.write(f"• **Average Business Contribution:** {management_summary['% of Total Business'].mean():.1f}% per category")
                            st.write(f"• **Workforce Productivity Range:** {management_summary['Hours per User'].min():.1f} - {management_summary['Hours per User'].max():.1f} hours per user")
                        
                        with insights_col2:
                            st.markdown("#### 📊 **Strategic Recommendations**")
                            
                            # Business priority distribution
                            priority_counts = management_summary['Business Priority'].value_counts()
                            resource_counts = management_summary['Resource Allocation'].value_counts()
                            
                            st.write("**Business Priority Distribution:**")
                            for priority, count in priority_counts.items():
                                percentage = (count / len(management_summary)) * 100
                                st.write(f"• {priority}: {count} categories ({percentage:.0f}%)")
                            
                            st.write("**Resource Allocation Status:**")
                            for resource, count in resource_counts.items():
                                percentage = (count / len(management_summary)) * 100
                                st.write(f"• {resource}: {count} categories ({percentage:.0f}%)")
                            
                            # Key action items
                            avg_productivity = management_summary['Hours per User'].mean()
                            underperforming = management_summary[management_summary['Hours per User'] < avg_productivity * 0.7]
                            if not underperforming.empty:
                                st.warning(f"⚠️ **Action Required:** {len(underperforming)} categories below 70% of average productivity")
                        
                        # === EXPORT SECTION ===
                        st.markdown("---")
                        st.subheader("📥 Export & Download")
                        
                        col_export1, col_export2, col_export3 = st.columns(3)
                        
                        with col_export1:
                            if st.button("📊 Download Management Dashboard", key="download_complete_billing"):
                                csv_complete = management_summary.to_csv(index=False)
                                st.download_button(
                                    label="📊 Download Management Dashboard",
                                    data=csv_complete,
                                    file_name="billing_type_management_dashboard.csv",
                                    mime="text/csv"
                                )
                        
                        with col_export2:
                            if st.button("🎯 Download Business Priorities", key="download_priorities"):
                                priorities_data = management_summary[['Billing type', 'Business Priority', 'Resource Allocation', 'Activity Level']]
                                csv_priorities = priorities_data.to_csv(index=False)
                                st.download_button(
                                    label="🎯 Download Business Priorities",
                                    data=csv_priorities,
                                    file_name="business_priorities_summary.csv",
                                    mime="text/csv"
                                )
                        
                        with col_export3:
                            if st.button("📈 Download Performance Metrics", key="download_performance"):
                                performance_data = management_summary[['Billing type', 'Total Hours', 'Active Users', 'Hours per User', '% of Total Business']]
                                csv_performance = performance_data.to_csv(index=False)
                                st.download_button(
                                    label="📈 Download Performance Metrics",
                                    data=csv_performance,
                                    file_name="performance_metrics_report.csv",
                                    mime="text/csv"
                                )
                    
                    else:
                        st.warning("⚠️ No billing type data available for analysis with current filters.")
                        st.info("Please adjust your filter selections to include data with billing type information.")
                
                else:
                    st.error("⚠️ Required columns 'Billing type' and/or 'Total' not found in the data. Please ensure your Excel file contains these columns for billing type analysis.")
                    
            except Exception as e:
                st.error(f"❌ Error loading default file for billing analysis: {str(e)}")
        else:
            st.warning(f"⚠️ Default file '{default_file}' not found. Please upload an Excel file for billing type analysis.")
    
    else:
        # Handle uploaded file for billing analysis
        st.info("📁 Please upload an Excel file to perform billing type analysis.")
        # You can add similar logic here for uploaded files if needed

# ===============================================
# � BILLABLE TYPE ANALYSIS PAGE
# ===============================================
elif page == "🔖 Billable Type":
    st.title("🔖 Billable Type Analysis - Detailed Type Management Dashboard")
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 15px; border-radius: 10px; margin-bottom: 20px;">
        <h3 style="color: white; margin: 0; text-align: center;">
            🎯 Comprehensive Type-Based Analysis & Resource Management Intelligence
        </h3>
    </div>
    """, unsafe_allow_html=True)
    
    # File uploader for billable type analysis
    uploaded_file = st.file_uploader(
        "📁 Choose an Excel file for Billable Type Analysis",
        type=['xlsx', 'xls'],
        help="Select an Excel file to analyze billable types and resource allocation",
        key="billable_type_file_uploader"
    )
    
    # Load data for billable type analysis
    if uploaded_file is None:
        # Use default file for billable type analysis
        default_file = "Report.xlsx"
        if os.path.exists(default_file):
            st.info(f"📁 No file uploaded. Loading default file: {default_file}")
            
            try:
                # Load the default Excel file
                excel_file = pd.ExcelFile(default_file)
                sheet_names = excel_file.sheet_names
                
                # Sheet selection
                if len(sheet_names) > 1:
                    selected_sheet_billable_type = st.selectbox("📋 Select Sheet for Billable Type Analysis:", sheet_names, key="sheet_billable_type")
                else:
                    selected_sheet_billable_type = sheet_names[0]
                    st.info(f"📄 Using sheet: {selected_sheet_billable_type}")
                
                # Load the selected sheet
                df_billable_type = pd.read_excel(default_file, sheet_name=selected_sheet_billable_type)
                
                if df_billable_type is not None and len(df_billable_type) > 0:
                    # Apply filters to billable type analysis data
                    filtered_df_billable_type = create_cascading_filters(df_billable_type, "_billable_type_analysis")
                    
                    # Display basic info
                    st.subheader("📊 Billable Type Analysis Overview")
                    total_rows_billable_type = len(df_billable_type)
                    filtered_rows_billable_type = len(filtered_df_billable_type)
                    st.write(f"**Total Records:** {total_rows_billable_type:,} | **Filtered Records:** {filtered_rows_billable_type:,}")
                    
                    # Check if type data is available
                    if 'Type' in filtered_df_billable_type.columns and 'Total' in filtered_df_billable_type.columns:
                        
                        # === EXECUTIVE SUMMARY SECTION ===
                        st.markdown("---")
                        st.subheader("📊 Executive Summary")
                        
                        # Create comprehensive type analysis for management insights
                        agg_dict = {
                            'Total': ['sum', 'count', 'mean'],
                            'User': ['nunique'],
                        }
                        
                        # Add optional columns only if they exist
                        if 'Week Number' in filtered_df_billable_type.columns:
                            agg_dict['Week Number'] = 'nunique'
                        if 'Month' in filtered_df_billable_type.columns:
                            agg_dict['Month'] = 'nunique'
                        if 'Billing type' in filtered_df_billable_type.columns:
                            agg_dict['Billing type'] = 'nunique'
                        if 'Category' in filtered_df_billable_type.columns:
                            agg_dict['Category'] = 'nunique'
                        if 'Manager' in filtered_df_billable_type.columns:
                            agg_dict['Manager'] = 'nunique'
                        if 'Business Unit' in filtered_df_billable_type.columns:
                            agg_dict['Business Unit'] = 'nunique'
                        
                        type_comprehensive = filtered_df_billable_type.groupby('Type').agg(agg_dict).round(2)
                        
                        # Flatten column names for management insights
                        if 'Month' in filtered_df_billable_type.columns and 'Week Number' in filtered_df_billable_type.columns:
                            type_comprehensive.columns = [
                                'Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Unique Users', 
                                'Active Weeks', 'Active Months', 'Billing Types', 'Categories', 'Managers', 'Business Units'
                            ]
                        elif 'Week Number' in filtered_df_billable_type.columns:
                            base_cols = ['Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Unique Users', 'Active Weeks']
                            extra_cols = []
                            if 'Billing type' in filtered_df_billable_type.columns:
                                extra_cols.append('Billing Types')
                            if 'Category' in filtered_df_billable_type.columns:
                                extra_cols.append('Categories')
                            if 'Manager' in filtered_df_billable_type.columns:
                                extra_cols.append('Managers')
                            if 'Business Unit' in filtered_df_billable_type.columns:
                                extra_cols.append('Business Units')
                            type_comprehensive.columns = base_cols + extra_cols
                        else:
                            base_cols = ['Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Unique Users']
                            extra_cols = []
                            if 'Billing type' in filtered_df_billable_type.columns:
                                extra_cols.append('Billing Types')
                            if 'Category' in filtered_df_billable_type.columns:
                                extra_cols.append('Categories')
                            if 'Manager' in filtered_df_billable_type.columns:
                                extra_cols.append('Managers')
                            if 'Business Unit' in filtered_df_billable_type.columns:
                                extra_cols.append('Business Units')
                            type_comprehensive.columns = base_cols + extra_cols
                        
                        type_comprehensive = type_comprehensive.reset_index()
                        
                        # Add management-focused calculated metrics
                        type_comprehensive['Hours per User'] = (type_comprehensive['Total Hours'] / type_comprehensive['Unique Users']).round(1)
                        type_comprehensive['% of Total Business'] = (type_comprehensive['Total Hours'] / type_comprehensive['Total Hours'].sum() * 100).round(1)
                        type_comprehensive['User Productivity'] = (type_comprehensive['Total Hours'] / type_comprehensive['Total Entries']).round(1)
                        type_comprehensive['Entry Rate per User'] = (type_comprehensive['Total Entries'] / type_comprehensive['Unique Users']).round(1)
                        type_comprehensive['Business Rank'] = type_comprehensive['Total Hours'].rank(method='dense', ascending=False).astype(int)
                        type_comprehensive['Productivity Rank'] = type_comprehensive['Hours per User'].rank(method='dense', ascending=False).astype(int)
                        type_comprehensive['Utilization Score'] = ((type_comprehensive['Total Hours'] / type_comprehensive['Total Hours'].max()) * 100).round(1)
                        
                        # Type Performance Classification
                        type_comprehensive['Business Priority'] = type_comprehensive['% of Total Business'].apply(
                            lambda x: '🌟 Strategic Type' if x >= 25 else '🎯 Key Type' if x >= 15 else '📊 Standard Type' if x >= 5 else '🔧 Support Type'
                        )
                        type_comprehensive['Resource Scale'] = type_comprehensive['Unique Users'].apply(
                            lambda x: '🏢 High Resource' if x >= 20 else '👥 Medium Resource' if x >= 10 else '👤 Low Resource'
                        )
                        type_comprehensive['Performance Status'] = type_comprehensive.apply(
                            lambda row: '🏆 Outstanding' if row['Hours per User'] >= type_comprehensive['Hours per User'].quantile(0.8) and row['% of Total Business'] >= 15
                            else '⭐ Excellent' if row['Hours per User'] >= type_comprehensive['Hours per User'].quantile(0.6)
                            else '✅ Good' if row['Hours per User'] >= type_comprehensive['Hours per User'].mean()
                            else '⚠️ Needs Review' if row['Hours per User'] < type_comprehensive['Hours per User'].quantile(0.3)
                            else '📊 Average', axis=1
                        )
                        
                        # Add Activity Level based on available data
                        if 'Active Weeks' in type_comprehensive.columns:
                            type_comprehensive['Activity Level'] = type_comprehensive['Active Weeks'].apply(
                                lambda x: '🔥 Highly Active' if x >= 10 else '📈 Active' if x >= 6 else '📊 Moderate'
                            )
                        else:
                            # Use Total Entries as a proxy for activity level
                            type_comprehensive['Activity Level'] = type_comprehensive['Total Entries'].apply(
                                lambda x: '🔥 Highly Active' if x >= 300 else '📈 Active' if x >= 100 else '📊 Moderate'
                            )
                        
                        # Add Diversity Metrics if available
                        if 'Categories' in type_comprehensive.columns:
                            type_comprehensive['Work Diversity'] = type_comprehensive['Categories'].apply(
                                lambda x: '🎯 Specialized' if x <= 3 else '🔄 Balanced' if x <= 7 else '🌐 Diversified'
                            )
                        
                        # Create a management-focused summary table with enhanced information
                        available_columns = ['Type', 'Business Rank', 'Total Hours', '% of Total Business', 'Unique Users', 
                                           'Hours per User', 'Productivity Rank', 'Total Entries', 'Entry Rate per User']
                        
                        # Add optional columns if they exist
                        optional_columns = ['Utilization Score', 'Business Priority', 'Resource Scale', 
                                          'Performance Status', 'Activity Level']
                        
                        if 'Work Diversity' in type_comprehensive.columns:
                            optional_columns.append('Work Diversity')
                        
                        management_summary_type = type_comprehensive[available_columns + optional_columns].sort_values('Total Hours', ascending=False)
                        
                        # Key metrics dashboard
                        col1, col2, col3, col4, col5 = st.columns(5)
                        
                        total_types = len(management_summary_type)
                        total_hours_all_types = management_summary_type['Total Hours'].sum()
                        avg_user_productivity = management_summary_type['Hours per User'].mean()
                        total_unique_users = management_summary_type['Unique Users'].sum()
                        top_type = management_summary_type.iloc[0]['Type']  # First row is highest due to sorting
                        
                        with col1:
                            st.metric("🔖 Billable Types", total_types)
                        with col2:
                            st.metric("⏰ Total Hours", f"{total_hours_all_types:,.0f}")
                        with col3:
                            st.metric("📈 Avg User Productivity", f"{avg_user_productivity:.1f} hrs/user")
                        with col4:
                            st.metric("👥 Total Users", f"{total_unique_users:,}")
                        with col5:
                            st.metric("🏆 Top Type", top_type[:12] + "..." if len(top_type) > 12 else top_type)
                        
                        # === ENHANCED MANAGEMENT INSIGHTS TABLE ===
                        st.markdown("---")
                        st.subheader("📋 Comprehensive Type Dashboard - Business Intelligence")
                        
                        # Display table with enhanced information
                        st.markdown("**🔖 Complete Billable Type Analysis with Strategic Business Metrics**")
                        
                        # Create tabs for different views of the data
                        type_tab1, type_tab2, type_tab3, type_tab4 = st.tabs(["🎯 Business Overview", "📊 Performance Metrics", "🏢 Resource Analysis", "🔍 Detailed Analysis"])
                        
                        with type_tab1:
                            # Core business view
                            business_view = management_summary_type[[
                                'Type', 'Business Rank', 'Total Hours', '% of Total Business', 
                                'Unique Users', 'Hours per User', 'Business Priority', 'Performance Status'
                            ]].copy()
                            
                            st.dataframe(
                                business_view.style.format({
                                    'Total Hours': '{:,.0f}',
                                    '% of Total Business': '{:.1f}%',
                                    'Hours per User': '{:.1f}',
                                    'Unique Users': '{:,.0f}',
                                    'Business Rank': '#{:.0f}'
                                }).background_gradient(subset=['Total Hours', '% of Total Business', 'Hours per User'], cmap='RdYlGn'),
                                use_container_width=True,
                                height=400
                            )
                        
                        with type_tab2:
                            # Performance and productivity metrics
                            performance_view = management_summary_type[[
                                'Type', 'Productivity Rank', 'Hours per User', 'Total Entries', 
                                'Entry Rate per User', 'Utilization Score', 'Resource Scale', 'Activity Level'
                            ]].copy()
                            
                            st.dataframe(
                                performance_view.style.format({
                                    'Hours per User': '{:.1f}',
                                    'Total Entries': '{:,.0f}',
                                    'Entry Rate per User': '{:.1f}',
                                    'Utilization Score': '{:.1f}%',
                                    'Productivity Rank': '#{:.0f}'
                                }).background_gradient(subset=['Hours per User', 'Utilization Score', 'Entry Rate per User'], cmap='RdYlGn'),
                                use_container_width=True,
                                height=400
                            )
                        
                        with type_tab3:
                            # Resource allocation and diversity metrics
                            resource_cols = ['Type', 'Unique Users', 'Business Priority', 'Resource Scale', 'Performance Status']
                            if 'Work Diversity' in management_summary_type.columns:
                                resource_cols.append('Work Diversity')
                            
                            resource_view = management_summary_type[resource_cols].copy()
                            
                            st.dataframe(
                                resource_view.style.format({
                                    'Unique Users': '{:,.0f}'
                                }),
                                use_container_width=True,
                                height=400
                            )
                        
                        with type_tab4:
                            # Complete detailed analysis
                            st.dataframe(
                                management_summary_type.style.format({
                                    'Total Hours': '{:,.0f}',
                                    '% of Total Business': '{:.1f}%',
                                    'Hours per User': '{:.1f}',
                                    'Unique Users': '{:,.0f}',
                                    'Total Entries': '{:,.0f}',
                                    'Entry Rate per User': '{:.1f}',
                                    'Utilization Score': '{:.1f}%',
                                    'Business Rank': '#{:.0f}',
                                    'Productivity Rank': '#{:.0f}'
                                }).background_gradient(subset=['Total Hours', 'Hours per User', 'Utilization Score'], cmap='RdYlGn'),
                                use_container_width=True,
                                height=500
                            )
                        
                        # === BUSINESS INSIGHTS SUMMARY ===
                        st.markdown("---")
                        st.subheader("💡 Strategic Type & Business Insights")
                        
                        insights_col1, insights_col2, insights_col3 = st.columns(3)
                        
                        with insights_col1:
                            st.markdown("#### 🏆 **Top Performing Types**")
                            top_3_types = management_summary_type.head(3)
                            for idx, (_, row) in enumerate(top_3_types.iterrows(), 1):
                                st.write(f"**{idx}. {row['Type']}**")
                                st.write(f"   📊 {row['Total Hours']:,.0f} hours ({row['% of Total Business']:.1f}%)")
                                st.write(f"   👥 {row['Unique Users']} users | ⚡ {row['Hours per User']:.1f} hrs/user")
                                st.write(f"   🎯 {row['Performance Status']} | {row['Business Priority']}")
                        
                        with insights_col2:
                            st.markdown("#### ⭐ **Productivity Leaders**")
                            productivity_leaders = management_summary_type.nsmallest(3, 'Productivity Rank')
                            for idx, (_, row) in enumerate(productivity_leaders.iterrows(), 1):
                                st.write(f"**{idx}. {row['Type']}**")
                                st.write(f"   ⚡ {row['Hours per User']:.1f} hrs/user (Rank #{row['Productivity Rank']:.0f})")
                                st.write(f"   📋 {row['Entry Rate per User']:.1f} entries/user")
                                st.write(f"   🎯 {row['Utilization Score']:.1f}% utilization")
                        
                        with insights_col3:
                            st.markdown("#### 🎯 **Strategic Focus Areas**")
                            needs_review = management_summary_type[
                                management_summary_type['Performance Status'].isin(['⚠️ Needs Review'])
                            ]
                            if not needs_review.empty:
                                st.write("**📈 Optimization Opportunities:**")
                                for _, row in needs_review.head(3).iterrows():
                                    st.write(f"• **{row['Type']}**")
                                    st.write(f"  👥 {row['Unique Users']} users | {row['Hours per User']:.1f} hrs/user")
                                    st.write(f"  💡 Performance enhancement focus")
                            else:
                                st.success("✅ All types performing excellently!")
                                
                                # Show growth opportunities
                                st.markdown("**🚀 Growth Opportunities:**")
                                low_resource = management_summary_type[
                                    management_summary_type['Resource Scale'] == '👤 Low Resource'
                                ]
                                if not low_resource.empty:
                                    for _, row in low_resource.head(2).iterrows():
                                        st.write(f"• **{row['Type']}**: Resource expansion potential")
                                else:
                                    st.write("Optimal resource allocation achieved!")
                        
                        # === TYPE UTILIZATION ANALYSIS ===
                        st.markdown("---")
                        st.subheader("📊 Type Utilization & Resource Analysis")
                        
                        util_col1, util_col2 = st.columns(2)
                        
                        with util_col1:
                            # Type resource vs productivity scatter plot
                            fig_type_util = px.scatter(
                                management_summary_type,
                                x='Unique Users',
                                y='Hours per User',
                                size='Total Hours',
                                color='Performance Status',
                                color_discrete_map={
                                    '🏆 Outstanding': '#FFD700',
                                    '⭐ Excellent': '#32CD32',
                                    '✅ Good': '#87CEEB', 
                                    '📊 Average': '#DDA0DD',
                                    '⚠️ Needs Review': '#FF6347'
                                },
                                hover_name='Type',
                                title="👥 Resource Count vs User Productivity Analysis",
                                hover_data=['% of Total Business', 'Business Priority']
                            )
                            fig_type_util.update_layout(height=500)
                            st.plotly_chart(fig_type_util, use_container_width=True)
                        
                        with util_col2:
                            # Business priority distribution
                            priority_dist = management_summary_type['Business Priority'].value_counts().reset_index()
                            priority_dist.columns = ['Business Priority', 'Count']
                            
                            fig_priority = px.pie(
                                priority_dist,
                                values='Count',
                                names='Business Priority',
                                title="🎯 Business Priority Distribution",
                                color_discrete_map={
                                    '🌟 Strategic Type': '#FF6B6B',
                                    '🎯 Key Type': '#4ECDC4',
                                    '📊 Standard Type': '#45B7D1',
                                    '🔧 Support Type': '#96CEB4'
                                }
                            )
                            fig_priority.update_layout(height=500, showlegend=True)
                            st.plotly_chart(fig_priority, use_container_width=True)
                        
                        # === INDIVIDUAL USER ANALYSIS ===
                        st.markdown("---")
                        st.subheader("👤 Individual User Analysis - Detailed User Performance")
                        
                        # Create user-level analysis
                        if 'User' in filtered_df_billable_type.columns:
                            user_analysis = filtered_df_billable_type.groupby(['User', 'Type']).agg({
                                'Total': ['sum', 'count', 'mean'],
                                'Week Number': 'nunique' if 'Week Number' in filtered_df_billable_type.columns else 'first',
                                'Month': 'nunique' if 'Month' in filtered_df_billable_type.columns else 'first'
                            }).round(2)
                            
                            # Flatten column names
                            if 'Week Number' in filtered_df_billable_type.columns:
                                user_analysis.columns = ['Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Active Weeks', 'Active Months']
                            else:
                                user_analysis.columns = ['Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Type', 'Type2']
                                user_analysis = user_analysis[['Total Hours', 'Total Entries', 'Avg Hours per Entry']]
                            
                            user_analysis = user_analysis.reset_index()
                            
                            # Add user performance metrics
                            user_analysis['Hours per Week'] = (user_analysis['Total Hours'] / user_analysis.get('Active Weeks', 1)).round(1)
                            user_analysis['Productivity Score'] = ((user_analysis['Total Hours'] / user_analysis['Total Hours'].max()) * 100).round(1)
                            user_analysis['Performance Rating'] = user_analysis['Productivity Score'].apply(
                                lambda x: '🏆 Excellent' if x >= 80 else '⭐ Very Good' if x >= 60 else '✅ Good' if x >= 40 else '📊 Average'
                            )
                            
                            # User type specialization
                            user_type_counts = filtered_df_billable_type.groupby('User')['Type'].nunique().reset_index()
                            user_type_counts.columns = ['User', 'Type_Count']
                            user_analysis = user_analysis.merge(user_type_counts, on='User', how='left')
                            user_analysis['Specialization'] = user_analysis['Type_Count'].apply(
                                lambda x: '🎯 Specialist' if x <= 2 else '🔄 Multi-Type' if x <= 3 else '🌐 Generalist'
                            )
                            
                            # Create user analysis tabs
                            user_tab1, user_tab2, user_tab3 = st.tabs(["👤 User Overview", "📊 Performance Rankings", "🔍 Detailed User Data"])
                            
                            with user_tab1:
                                st.markdown("**👤 Top Performing Users by Type**")
                                
                                # Show top users for each type
                                for type_name in filtered_df_billable_type['Type'].unique():
                                    type_users = user_analysis[user_analysis['Type'] == type_name].nlargest(5, 'Total Hours')
                                    if not type_users.empty:
                                        st.markdown(f"#### **{type_name} - Top Contributors**")
                                        cols = st.columns(5)
                                        for idx, (_, user_row) in enumerate(type_users.iterrows()):
                                            if idx < 5:
                                                with cols[idx]:
                                                    st.metric(
                                                        f"#{idx+1} {user_row['User'][:15]}{'...' if len(user_row['User']) > 15 else ''}",
                                                        f"{user_row['Total Hours']:.0f}h",
                                                        f"{user_row['Performance Rating']}"
                                                    )
                            
                            with user_tab2:
                                st.markdown("**📊 User Performance Rankings**")
                                
                                # Overall top performers
                                top_performers = user_analysis.groupby('User').agg({
                                    'Total Hours': 'sum',
                                    'Total Entries': 'sum',
                                    'Productivity Score': 'mean',
                                    'Performance Rating': 'first',
                                    'Specialization': 'first'
                                }).reset_index().nlargest(10, 'Total Hours')
                                
                                top_performers['Rank'] = range(1, len(top_performers) + 1)
                                top_performers = top_performers[['Rank', 'User', 'Total Hours', 'Total Entries', 'Productivity Score', 'Performance Rating', 'Specialization']]
                                
                                st.dataframe(
                                    top_performers.style.format({
                                        'Total Hours': '{:.0f}',
                                        'Total Entries': '{:.0f}',
                                        'Productivity Score': '{:.1f}%',
                                        'Rank': '#{:.0f}'
                                    }).background_gradient(subset=['Total Hours', 'Productivity Score'], cmap='RdYlGn'),
                                    use_container_width=True,
                                    height=400
                                )
                            
                            with user_tab3:
                                st.markdown("**🔍 Complete User Analysis Data**")
                                
                                # Complete user data with search functionality
                                search_user = st.text_input("🔍 Search for specific user:", placeholder="Enter user name...")
                                
                                display_users = user_analysis.copy()
                                if search_user:
                                    display_users = display_users[display_users['User'].str.contains(search_user, case=False, na=False)]
                                
                                st.dataframe(
                                    display_users.style.format({
                                        'Total Hours': '{:.0f}',
                                        'Total Entries': '{:.0f}',
                                        'Avg Hours per Entry': '{:.1f}',
                                        'Hours per Week': '{:.1f}',
                                        'Productivity Score': '{:.1f}%'
                                    }).background_gradient(subset=['Total Hours', 'Productivity Score'], cmap='RdYlGn'),
                                    use_container_width=True,
                                    height=500
                                )
                                
                                # User statistics summary
                                col1, col2, col3, col4 = st.columns(4)
                                with col1:
                                    st.metric("👥 Total Users", len(user_analysis['User'].unique()))
                                with col2:
                                    avg_hours = user_analysis.groupby('User')['Total Hours'].sum().mean()
                                    st.metric("📊 Avg Hours/User", f"{avg_hours:.0f}")
                                with col3:
                                    specialists = len(user_analysis[user_analysis['Specialization'] == '🎯 Specialist']['User'].unique())
                                    st.metric("🎯 Specialists", specialists)
                                with col4:
                                    excellent_users = len(user_analysis[user_analysis['Performance Rating'] == '🏆 Excellent']['User'].unique())
                                    st.metric("🏆 Excellent Users", excellent_users)
                            
                            # === USER DISTRIBUTION CHARTS ===
                            st.markdown("---")
                            st.subheader("📈 User Distribution & Performance Charts")
                            
                            chart_col1, chart_col2 = st.columns(2)
                            
                            with chart_col1:
                                # User performance distribution
                                user_summary = user_analysis.groupby('User').agg({
                                    'Total Hours': 'sum',
                                    'Performance Rating': 'first'
                                }).reset_index()
                                
                                fig_user_perf = px.histogram(
                                    user_summary,
                                    x='Performance Rating',
                                    title="👤 User Performance Distribution",
                                    color='Performance Rating',
                                    color_discrete_map={
                                        '🏆 Excellent': '#FFD700',
                                        '⭐ Very Good': '#32CD32',
                                        '✅ Good': '#87CEEB',
                                        '📊 Average': '#DDA0DD'
                                    }
                                )
                                fig_user_perf.update_layout(height=400, showlegend=False)
                                st.plotly_chart(fig_user_perf, use_container_width=True)
                            
                            with chart_col2:
                                # User specialization distribution
                                user_spec = user_analysis.groupby('User')['Specialization'].first().value_counts().reset_index()
                                user_spec.columns = ['Specialization', 'Count']
                                
                                fig_user_spec = px.pie(
                                    user_spec,
                                    values='Count',
                                    names='Specialization',
                                    title="🎯 User Specialization Breakdown",
                                    color_discrete_map={
                                        '🎯 Specialist': '#FF6B6B',
                                        '🔄 Multi-Type': '#4ECDC4',
                                        '🌐 Generalist': '#45B7D1'
                                    }
                                )
                                fig_user_spec.update_layout(height=400)
                                st.plotly_chart(fig_user_spec, use_container_width=True)
                            
                            # === ADDITIONAL USER EXPORT ===
                            st.markdown("### 📥 User Analysis Export")
                            col_user_export1, col_user_export2 = st.columns(2)
                            
                            with col_user_export1:
                                if st.button("👤 Download User Analysis", key="download_user_billable_type"):
                                    user_export_data = user_analysis[['User', 'Type', 'Total Hours', 'Total Entries', 'Performance Rating', 'Specialization']]
                                    csv_user = user_export_data.to_csv(index=False)
                                    st.download_button(
                                        label="👤 Download User Analysis",
                                        data=csv_user,
                                        file_name="billable_type_user_analysis.csv",
                                        mime="text/csv"
                                    )
                            
                            with col_user_export2:
                                if st.button("🏆 Download Top Performers", key="download_top_performers_billable_type"):
                                    top_performers_export = top_performers.copy()
                                    csv_top = top_performers_export.to_csv(index=False)
                                    st.download_button(
                                        label="🏆 Download Top Performers",
                                        data=csv_top,
                                        file_name="billable_type_top_performers.csv",
                                        mime="text/csv"
                                    )
                        
                        else:
                            st.warning("⚠️ User column not available for individual analysis.")
                        
                        # === EXPORT SECTION ===
                        st.markdown("---")
                        st.subheader("📥 Export & Download")
                        
                        col_export1, col_export2, col_export3 = st.columns(3)
                        
                        with col_export1:
                            if st.button("📊 Download Complete Analysis", key="download_complete_billable_type"):
                                csv_complete = management_summary_type.to_csv(index=False)
                                st.download_button(
                                    label="📊 Download Complete Analysis",
                                    data=csv_complete,
                                    file_name="billable_type_complete_analysis.csv",
                                    mime="text/csv"
                                )
                        
                        with col_export2:
                            if st.button("🎯 Download Business Metrics", key="download_business_billable_type"):
                                business_data = management_summary_type[['Type', 'Total Hours', 'Unique Users', 'Hours per User', '% of Total Business', 'Performance Status']]
                                csv_business = business_data.to_csv(index=False)
                                st.download_button(
                                    label="🎯 Download Business Metrics",
                                    data=csv_business,
                                    file_name="billable_type_business_metrics.csv",
                                    mime="text/csv"
                                )
                        
                        with col_export3:
                            if st.button("👥 Download Resource Analysis", key="download_resource_billable_type"):
                                resource_data = management_summary_type[['Type', 'Unique Users', 'Resource Scale', 'Activity Level', 'Entry Rate per User', 'Business Priority']]
                                csv_resource = resource_data.to_csv(index=False)
                                st.download_button(
                                    label="👥 Download Resource Analysis",
                                    data=csv_resource,
                                    file_name="billable_type_resource_analysis.csv",
                                    mime="text/csv"
                                )
                    
                    else:
                        st.warning("⚠️ No type data available for analysis with current filters.")
                        st.info("Please adjust your filter selections to include data with type information.")
                
                else:
                    st.error("⚠️ Required columns 'Type' and/or 'Total' not found in the data. Please ensure your Excel file contains these columns for billable type analysis.")
                    
            except Exception as e:
                st.error(f"❌ Error loading default file for billable type analysis: {str(e)}")
        else:
            st.warning(f"⚠️ Default file '{default_file}' not found. Please upload an Excel file for billable type analysis.")
    
    else:
        # Handle uploaded file for billable type analysis
        st.info("📁 Please upload an Excel file to perform billable type analysis.")
        # You can add similar logic here for uploaded files if needed

# ===============================================
# �📂 CATEGORY ANALYSIS PAGE
# ===============================================
elif page == "📂 Category Analysis":
    st.title("📂 Category Analysis - Management Dashboard")
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 15px; border-radius: 10px; margin-bottom: 20px;">
        <h3 style="color: white; margin: 0; text-align: center;">
            🎯 Professional Category Performance & Resource Analysis
        </h3>
    </div>
    """, unsafe_allow_html=True)
    
    # File uploader for category analysis
    uploaded_file = st.file_uploader(
        "📁 Choose an Excel file for Category Analysis",
        type=['xlsx', 'xls'],
        help="Select an Excel file to analyze category performance",
        key="category_file_uploader"
    )
    
    # Load data for category analysis
    if uploaded_file is None:
        # Use default file for category analysis
        default_file = "Report.xlsx"
        if os.path.exists(default_file):
            st.info(f"📁 No file uploaded. Loading default file: {default_file}")
            
            try:
                # Load the default Excel file
                excel_file = pd.ExcelFile(default_file)
                sheet_names = excel_file.sheet_names
                
                # Sheet selection
                if len(sheet_names) > 1:
                    selected_sheet_category = st.selectbox("📋 Select Sheet for Category Analysis:", sheet_names, key="sheet_category")
                else:
                    selected_sheet_category = sheet_names[0]
                    st.info(f"📄 Using sheet: {selected_sheet_category}")
                
                # Load the selected sheet
                df_category = pd.read_excel(default_file, sheet_name=selected_sheet_category)
                
                if df_category is not None and len(df_category) > 0:
                    # Apply filters to category analysis data
                    filtered_df_category = create_cascading_filters(df_category, "_category_analysis")
                    
                    # Display basic info
                    st.subheader("📊 Category Analysis Overview")
                    total_rows_category = len(df_category)
                    filtered_rows_category = len(filtered_df_category)
                    st.write(f"**Total Records:** {total_rows_category:,} | **Filtered Records:** {filtered_rows_category:,}")
                    
                    # Check if category data is available
                    if 'Category' in filtered_df_category.columns and 'Total' in filtered_df_category.columns:
                        
                        # === EXECUTIVE SUMMARY SECTION ===
                        st.markdown("---")
                        st.subheader("📊 Executive Summary")
                        
                        # Create comprehensive category analysis for management insights
                        agg_dict = {
                            'Total': ['sum', 'count', 'mean'],
                            'User': ['nunique'],
                        }
                        
                        # Add optional columns only if they exist
                        if 'Week Number' in filtered_df_category.columns:
                            agg_dict['Week Number'] = 'nunique'
                        if 'Month' in filtered_df_category.columns:
                            agg_dict['Month'] = 'nunique'
                        
                        category_comprehensive = filtered_df_category.groupby('Category').agg(agg_dict).round(2)
                        
                        # Flatten column names for management insights
                        if 'Month' in filtered_df_category.columns and 'Week Number' in filtered_df_category.columns:
                            category_comprehensive.columns = [
                                'Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Active Users', 
                                'Active Weeks', 'Active Months'
                            ]
                        elif 'Week Number' in filtered_df_category.columns:
                            category_comprehensive.columns = [
                                'Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Active Users', 
                                'Active Weeks'
                            ]
                        else:
                            category_comprehensive.columns = [
                                'Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Active Users'
                            ]
                        category_comprehensive = category_comprehensive.reset_index()
                        
                        # Add management-focused calculated metrics
                        category_comprehensive['Hours per User'] = (category_comprehensive['Total Hours'] / category_comprehensive['Active Users']).round(1)
                        category_comprehensive['% of Total Business'] = (category_comprehensive['Total Hours'] / category_comprehensive['Total Hours'].sum() * 100).round(1)
                        category_comprehensive['User Productivity'] = (category_comprehensive['Total Hours'] / category_comprehensive['Total Entries']).round(1)
                        category_comprehensive['Avg Hours per Entry'] = (category_comprehensive['Total Hours'] / category_comprehensive['Total Entries']).round(2)
                        category_comprehensive['Entry Frequency'] = (category_comprehensive['Total Entries'] / category_comprehensive['Active Users']).round(1)
                        category_comprehensive['Business Rank'] = category_comprehensive['Total Hours'].rank(method='dense', ascending=False).astype(int)
                        category_comprehensive['Productivity Rank'] = category_comprehensive['Hours per User'].rank(method='dense', ascending=False).astype(int)
                        category_comprehensive['Utilization Score'] = ((category_comprehensive['Total Hours'] / category_comprehensive['Total Hours'].max()) * 100).round(1)
                        category_comprehensive['Business Priority'] = category_comprehensive['% of Total Business'].apply(
                            lambda x: '🔴 High Priority' if x >= 25 else '🟡 Medium Priority' if x >= 10 else '🟢 Low Priority'
                        )
                        category_comprehensive['Resource Allocation'] = category_comprehensive['Active Users'].apply(
                            lambda x: '👥 High Resources' if x >= 10 else '👤 Medium Resources' if x >= 5 else '👤 Low Resources'
                        )
                        category_comprehensive['Performance Status'] = category_comprehensive.apply(
                            lambda row: '🌟 Excellent' if row['Hours per User'] >= category_comprehensive['Hours per User'].quantile(0.75) and row['% of Total Business'] >= 15
                            else '✅ Good' if row['Hours per User'] >= category_comprehensive['Hours per User'].mean()
                            else '⚠️ Needs Attention' if row['Hours per User'] < category_comprehensive['Hours per User'].quantile(0.25)
                            else '📊 Average', axis=1
                        )
                        
                        # Add Activity Level based on available data
                        if 'Active Weeks' in category_comprehensive.columns:
                            category_comprehensive['Activity Level'] = category_comprehensive['Active Weeks'].apply(
                                lambda x: '📈 Ongoing' if x >= 4 else '📊 Regular' if x >= 2 else '📉 Sporadic'
                            )
                        else:
                            # Use Total Entries as a proxy for activity level
                            category_comprehensive['Activity Level'] = category_comprehensive['Total Entries'].apply(
                                lambda x: '📈 Ongoing' if x >= 100 else '📊 Regular' if x >= 20 else '📉 Sporadic'
                            )
                        
                        # Create a management-focused summary table with enhanced information
                        management_summary_category = category_comprehensive[[
                            'Category', 'Business Rank', 'Total Hours', '% of Total Business', 'Active Users', 
                            'Hours per User', 'Productivity Rank', 'Total Entries', 'Entry Frequency', 
                            'Avg Hours per Entry', 'Utilization Score', 'Business Priority', 'Resource Allocation', 
                            'Performance Status', 'Activity Level'
                        ]].sort_values('Total Hours', ascending=False)
                        
                        # Key metrics dashboard
                        col1, col2, col3, col4, col5 = st.columns(5)
                        
                        total_categories = len(management_summary_category)
                        total_hours_all_cat = management_summary_category['Total Hours'].sum()
                        avg_productivity_cat = management_summary_category['Hours per User'].mean()
                        total_users_all_cat = management_summary_category['Active Users'].sum()
                        most_productive_category = management_summary_category.iloc[0]['Category']  # First row is highest due to sorting
                        
                        with col1:
                            st.metric("📂 Categories", total_categories)
                        with col2:
                            st.metric("⏰ Total Business Hours", f"{total_hours_all_cat:,.0f}")
                        with col3:
                            st.metric("📈 Avg Productivity", f"{avg_productivity_cat:.1f} hrs/user")
                        with col4:
                            st.metric("👥 Total Workforce", f"{total_users_all_cat:,}")
                        with col5:
                            st.metric("🏆 Top Category", most_productive_category[:10] + "..." if len(most_productive_category) > 10 else most_productive_category)
                        
                        # === ENHANCED MANAGEMENT INSIGHTS TABLE ===
                        st.markdown("---")
                        st.subheader("📋 Comprehensive Management Dashboard - Category Performance")
                        
                        # Display table with enhanced information
                        st.markdown("**📊 Complete Category Analysis with Business Intelligence Metrics**")
                        
                        # Create tabs for different views of the data
                        table_tab1, table_tab2, table_tab3 = st.tabs(["🎯 Management Overview", "📈 Performance Metrics", "🔍 Detailed Analysis"])
                        
                        with table_tab1:
                            # Core management view
                            core_management_view = management_summary_category[[
                                'Category', 'Business Rank', 'Total Hours', '% of Total Business', 
                                'Active Users', 'Hours per User', 'Business Priority', 'Performance Status'
                            ]].copy()
                            
                            st.dataframe(
                                core_management_view.style.format({
                                    'Total Hours': '{:,.0f}',
                                    '% of Total Business': '{:.1f}%',
                                    'Hours per User': '{:.1f}',
                                    'Active Users': '{:,.0f}',
                                    'Business Rank': '#{:.0f}'
                                }).background_gradient(subset=['Total Hours', '% of Total Business', 'Hours per User'], cmap='RdYlGn'),
                                use_container_width=True,
                                height=400
                            )
                        
                        with table_tab2:
                            # Performance and productivity metrics
                            performance_view = management_summary_category[[
                                'Category', 'Productivity Rank', 'Hours per User', 'Total Entries', 
                                'Entry Frequency', 'Avg Hours per Entry', 'Utilization Score', 'Activity Level'
                            ]].copy()
                            
                            st.dataframe(
                                performance_view.style.format({
                                    'Hours per User': '{:.1f}',
                                    'Total Entries': '{:,.0f}',
                                    'Entry Frequency': '{:.1f}',
                                    'Avg Hours per Entry': '{:.2f}',
                                    'Utilization Score': '{:.1f}%',
                                    'Productivity Rank': '#{:.0f}'
                                }).background_gradient(subset=['Hours per User', 'Utilization Score', 'Entry Frequency'], cmap='RdYlGn'),
                                use_container_width=True,
                                height=400
                            )
                        
                        with table_tab3:
                            # Complete detailed analysis
                            st.dataframe(
                                management_summary_category.style.format({
                                    'Total Hours': '{:,.0f}',
                                    '% of Total Business': '{:.1f}%',
                                    'Hours per User': '{:.1f}',
                                    'Active Users': '{:,.0f}',
                                    'Total Entries': '{:,.0f}',
                                    'Entry Frequency': '{:.1f}',
                                    'Avg Hours per Entry': '{:.2f}',
                                    'Utilization Score': '{:.1f}%',
                                    'Business Rank': '#{:.0f}',
                                    'Productivity Rank': '#{:.0f}'
                                }).background_gradient(subset=['Total Hours', 'Hours per User', 'Utilization Score'], cmap='RdYlGn'),
                                use_container_width=True,
                                height=500
                            )
                        
                        # === BUSINESS INSIGHTS SUMMARY ===
                        st.markdown("---")
                        st.subheader("💡 Key Business Insights")
                        
                        insights_col1, insights_col2, insights_col3 = st.columns(3)
                        
                        with insights_col1:
                            st.markdown("#### 🏆 **Top Performers**")
                            top_3_categories = management_summary_category.head(3)
                            for idx, (_, row) in enumerate(top_3_categories.iterrows(), 1):
                                st.write(f"**{idx}. {row['Category']}**")
                                st.write(f"   📊 {row['Total Hours']:,.0f} hours ({row['% of Total Business']:.1f}%)")
                                st.write(f"   👥 {row['Active Users']} users | ⚡ {row['Hours per User']:.1f} hrs/user")
                                st.write(f"   📈 {row['Performance Status']} | {row['Business Priority']}")
                        
                        with insights_col2:
                            st.markdown("#### 📊 **Productivity Leaders**")
                            productivity_leaders = management_summary_category.nsmallest(3, 'Productivity Rank')
                            for idx, (_, row) in enumerate(productivity_leaders.iterrows(), 1):
                                st.write(f"**{idx}. {row['Category']}**")
                                st.write(f"   ⚡ {row['Hours per User']:.1f} hrs/user (Rank #{row['Productivity Rank']:.0f})")
                                st.write(f"   📋 {row['Entry Frequency']:.1f} entries/user")
                                st.write(f"   🎯 {row['Utilization Score']:.1f}% utilization")
                        
                        with insights_col3:
                            st.markdown("#### ⚠️ **Attention Required**")
                            attention_needed = management_summary_category[
                                management_summary_category['Performance Status'].isin(['⚠️ Needs Attention'])
                            ]
                            if not attention_needed.empty:
                                for _, row in attention_needed.head(3).iterrows():
                                    st.write(f"**{row['Category']}**")
                                    st.write(f"   📊 {row['Hours per User']:.1f} hrs/user")
                                    st.write(f"   👥 {row['Active Users']} users")
                                    st.write(f"   💡 Consider resource optimization")
                            else:
                                st.success("✅ All categories performing well!")
                                
                                # Show categories with improvement potential
                                st.markdown("**💡 Growth Opportunities:**")
                                low_utilization = management_summary_category[
                                    management_summary_category['Utilization Score'] < 50
                                ]
                                if not low_utilization.empty:
                                    for _, row in low_utilization.head(2).iterrows():
                                        st.write(f"• **{row['Category']}**: {row['Utilization Score']:.1f}% utilization")
                                else:
                                    st.write("All categories well-utilized!")
                        
                        # === VISUALIZATION SECTION ===
                        st.markdown("---")
                        st.subheader("📊 Category Performance Visualizations")
                        
                        # Row 1: Business distribution and team allocation
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Business share pie chart
                            fig_pie_cat = px.pie(
                                management_summary_category, 
                                values='Total Hours', 
                                names='Category',
                                title="💼 Business Hours Distribution by Category",
                                color_discrete_sequence=px.colors.qualitative.Set3,
                                hover_data=['Active Users', 'Hours per User']
                            )
                            fig_pie_cat.update_traces(textposition='inside', textinfo='percent+label')
                            fig_pie_cat.update_layout(height=500, showlegend=True)
                            st.plotly_chart(fig_pie_cat, use_container_width=True)
                        
                        with col2:
                            # Resource allocation bar chart
                            fig_bar_users_cat = px.bar(
                                management_summary_category.head(10), 
                                x='Active Users', 
                                y='Category',
                                title="👥 Resource Allocation by Category (Top 10)",
                                color='Business Priority',
                                color_discrete_map={
                                    '🔴 High Priority': '#ff4444',
                                    '🟡 Medium Priority': '#ffaa00',
                                    '🟢 Low Priority': '#44ff44'
                                },
                                orientation='h',
                                hover_data=['Hours per User', '% of Total Business']
                            )
                            fig_bar_users_cat.update_layout(height=500, yaxis={'categoryorder':'total ascending'})
                            st.plotly_chart(fig_bar_users_cat, use_container_width=True)
                        
                        # Row 2: Productivity and performance metrics
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            # Productivity scatter plot
                            fig_scatter_cat = px.scatter(
                                management_summary_category,
                                x='Active Users',
                                y='Hours per User',
                                size='Total Hours',
                                color='Business Priority',
                                color_discrete_map={
                                    '🔴 High Priority': '#ff4444',
                                    '🟡 Medium Priority': '#ffaa00',
                                    '🟢 Low Priority': '#44ff44'
                                },
                                hover_name='Category',
                                title="⚡ Productivity vs Team Size Analysis",
                                hover_data=['% of Total Business']
                            )
                            fig_scatter_cat.update_layout(height=500)
                            st.plotly_chart(fig_scatter_cat, use_container_width=True)
                        
                        with col4:
                            # Business impact bar chart
                            fig_bar_impact_cat = px.bar(
                                management_summary_category.head(10),
                                x='Category',
                                y='% of Total Business',
                                title="📈 Business Impact by Category (Top 10)",
                                color='% of Total Business',
                                color_continuous_scale='RdYlGn',
                                hover_data=['Total Hours', 'Active Users', 'Hours per User']
                            )
                            fig_bar_impact_cat.update_layout(
                                height=500, 
                                xaxis_tickangle=45,
                                xaxis={'categoryorder':'total descending'}
                            )
                            st.plotly_chart(fig_bar_impact_cat, use_container_width=True)
                        
                        # === BUSINESS PRIORITIES SECTION ===
                        st.markdown("---")
                        st.subheader("🎯 Business Priorities & Strategic Insights")
                        
                        priority_col1, priority_col2 = st.columns(2)
                        
                        with priority_col1:
                            st.markdown("#### 🔴 **High Priority Categories**")
                            high_priority_cat = management_summary_category[management_summary_category['Business Priority'] == '🔴 High Priority']
                            if not high_priority_cat.empty:
                                for _, row in high_priority_cat.iterrows():
                                    st.write(f"• **{row['Category']}**: {row['% of Total Business']:.1f}% of business, {row['Active Users']} users")
                            else:
                                st.info("No high priority categories identified (≥25% of business)")
                            
                            st.markdown("#### 🟡 **Medium Priority Categories**")
                            medium_priority_cat = management_summary_category[management_summary_category['Business Priority'] == '🟡 Medium Priority']
                            if not medium_priority_cat.empty:
                                for _, row in medium_priority_cat.head(3).iterrows():
                                    st.write(f"• **{row['Category']}**: {row['% of Total Business']:.1f}% of business, {row['Active Users']} users")
                            else:
                                st.info("No medium priority categories identified (10-24% of business)")
                        
                        with priority_col2:
                            st.markdown("#### 🚀 **Top Performing Categories**")
                            high_performers_cat = management_summary_category.head(3)
                            for _, row in high_performers_cat.iterrows():
                                productivity_status = "🔥 Excellent" if row['Hours per User'] >= avg_productivity_cat * 1.2 else "✅ Good" if row['Hours per User'] >= avg_productivity_cat * 0.8 else "⚠️ Below Average"
                                st.write(f"🏆 **{row['Category']}**")
                                st.write(f"   📊 {row['Total Hours']:,.0f} hours | 👥 {row['Active Users']} users | {productivity_status}")
                            
                            st.markdown("#### ⚠️ **Areas Needing Attention**")
                            # Identify underutilized or low-productivity areas
                            underutilized_areas_cat = management_summary_category[
                                (management_summary_category['Hours per User'] < avg_productivity_cat * 0.7) |
                                (management_summary_category['% of Total Business'] < 2)
                            ].head(3)
                            
                            if not underutilized_areas_cat.empty:
                                for _, row in underutilized_areas_cat.iterrows():
                                    st.write(f"🔍 **{row['Category']}**: {row['Active Users']} users, {row['% of Total Business']:.1f}% business")
                            else:
                                st.success("✅ All categories performing within expected ranges")
                        
                        # === EXECUTIVE SUMMARY & INSIGHTS ===
                        st.markdown("---")
                        st.subheader("💡 Executive Summary & Business Insights")
                        
                        # Generate business insights
                        insights_col1, insights_col2 = st.columns(2)
                        
                        with insights_col1:
                            st.markdown("#### 🔍 **Business Performance Overview**")
                            
                            top_category = management_summary_category.iloc[0]  # Highest volume due to sorting
                            most_productive_category_detailed = management_summary_category.loc[management_summary_category['Hours per User'].idxmax()]
                            highest_resource_category = management_summary_category.loc[management_summary_category['Active Users'].idxmax()]
                            
                            st.write(f"• **Primary Revenue Driver:** {top_category['Category']} generating {top_category['% of Total Business']:.1f}% of total business")
                            st.write(f"• **Most Productive Category:** {most_productive_category_detailed['Category']} with {most_productive_category_detailed['Hours per User']:.1f} hours per user")
                            st.write(f"• **Largest Team Allocation:** {highest_resource_category['Category']} with {highest_resource_category['Active Users']} active users")
                            st.write(f"• **Average Business Contribution:** {management_summary_category['% of Total Business'].mean():.1f}% per category")
                            st.write(f"• **Workforce Productivity Range:** {management_summary_category['Hours per User'].min():.1f} - {management_summary_category['Hours per User'].max():.1f} hours per user")
                        
                        with insights_col2:
                            st.markdown("#### 📊 **Strategic Recommendations**")
                            
                            # Business priority distribution
                            priority_counts_cat = management_summary_category['Business Priority'].value_counts()
                            resource_counts_cat = management_summary_category['Resource Allocation'].value_counts()
                            
                            st.write("**Business Priority Distribution:**")
                            for priority, count in priority_counts_cat.items():
                                percentage = (count / len(management_summary_category)) * 100
                                st.write(f"• {priority}: {count} categories ({percentage:.0f}%)")
                            
                            st.write("**Resource Allocation Status:**")
                            for resource, count in resource_counts_cat.items():
                                percentage = (count / len(management_summary_category)) * 100
                                st.write(f"• {resource}: {count} categories ({percentage:.0f}%)")
                            
                            # Key action items
                            avg_productivity = management_summary_category['Hours per User'].mean()
                            underperforming = management_summary_category[management_summary_category['Hours per User'] < avg_productivity * 0.7]
                            if not underperforming.empty:
                                st.warning(f"⚠️ **Action Required:** {len(underperforming)} categories below 70% of average productivity")
                        
                        # === EXPORT SECTION ===
                        st.markdown("---")
                        st.subheader("📥 Export & Download")
                        
                        col_export1, col_export2, col_export3 = st.columns(3)
                        
                        with col_export1:
                            if st.button("📊 Download Management Dashboard", key="download_complete_category"):
                                csv_complete = management_summary_category.to_csv(index=False)
                                st.download_button(
                                    label="📊 Download Management Dashboard",
                                    data=csv_complete,
                                    file_name="category_management_dashboard.csv",
                                    mime="text/csv"
                                )
                        
                        with col_export2:
                            if st.button("🎯 Download Business Priorities", key="download_priorities_category"):
                                priorities_data = management_summary_category[['Category', 'Business Priority', 'Resource Allocation', 'Activity Level']]
                                csv_priorities = priorities_data.to_csv(index=False)
                                st.download_button(
                                    label="🎯 Download Business Priorities",
                                    data=csv_priorities,
                                    file_name="category_business_priorities.csv",
                                    mime="text/csv"
                                )
                        
                        with col_export3:
                            if st.button("📈 Download Performance Metrics", key="download_performance_category"):
                                performance_data = management_summary_category[['Category', 'Total Hours', 'Active Users', 'Hours per User', '% of Total Business']]
                                csv_performance = performance_data.to_csv(index=False)
                                st.download_button(
                                    label="📈 Download Performance Metrics",
                                    data=csv_performance,
                                    file_name="category_performance_metrics.csv",
                                    mime="text/csv"
                                )
                    
                    else:
                        st.warning("⚠️ No category data available for analysis with current filters.")
                        st.info("Please adjust your filter selections to include data with category information.")
                
                else:
                    st.error("⚠️ Required columns 'Category' and/or 'Total' not found in the data. Please ensure your Excel file contains these columns for category analysis.")
                    
            except Exception as e:
                st.error(f"❌ Error loading default file for category analysis: {str(e)}")
        else:
            st.warning(f"⚠️ Default file '{default_file}' not found. Please upload an Excel file for category analysis.")
    
    else:
        # Handle uploaded file for category analysis
        st.info("📁 Please upload an Excel file to perform category analysis.")
        # You can add similar logic here for uploaded files if needed

# ===============================================
# 👨‍💼 MANAGER ANALYSIS PAGE
# ===============================================
elif page == "👨‍💼 Manager Analysis":
    st.title("👨‍💼 Manager Analysis - Management Review Dashboard")
    st.markdown("""
    <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); padding: 15px; border-radius: 10px; margin-bottom: 20px;">
        <h3 style="color: white; margin: 0; text-align: center;">
            🎯 Comprehensive Manager Performance & Team Leadership Analysis
        </h3>
    </div>
    """, unsafe_allow_html=True)
    
    # File uploader for manager analysis
    uploaded_file = st.file_uploader(
        "📁 Choose an Excel file for Manager Analysis",
        type=['xlsx', 'xls'],
        help="Select an Excel file to analyze manager performance and team leadership",
        key="manager_file_uploader"
    )
    
    # Load data for manager analysis
    if uploaded_file is None:
        # Use default file for manager analysis
        default_file = "Report.xlsx"
        if os.path.exists(default_file):
            st.info(f"📁 No file uploaded. Loading default file: {default_file}")
            
            try:
                # Load the default Excel file
                excel_file = pd.ExcelFile(default_file)
                sheet_names = excel_file.sheet_names
                
                # Sheet selection
                if len(sheet_names) > 1:
                    selected_sheet_manager = st.selectbox("📋 Select Sheet for Manager Analysis:", sheet_names, key="sheet_manager")
                else:
                    selected_sheet_manager = sheet_names[0]
                    st.info(f"📄 Using sheet: {selected_sheet_manager}")
                
                # Load the selected sheet
                df_manager = pd.read_excel(default_file, sheet_name=selected_sheet_manager)
                
                if df_manager is not None and len(df_manager) > 0:
                    # Apply filters to manager analysis data
                    filtered_df_manager = create_cascading_filters(df_manager, "_manager_analysis")
                    
                    # Display basic info
                    st.subheader("📊 Manager Analysis Overview")
                    total_rows_manager = len(df_manager)
                    filtered_rows_manager = len(filtered_df_manager)
                    st.write(f"**Total Records:** {total_rows_manager:,} | **Filtered Records:** {filtered_rows_manager:,}")
                    
                    # Check if manager data is available
                    if 'Manager' in filtered_df_manager.columns and 'Total' in filtered_df_manager.columns:
                        
                        # === EXECUTIVE SUMMARY SECTION ===
                        st.markdown("---")
                        st.subheader("📊 Executive Summary")
                        
                        # Create comprehensive manager analysis for management insights
                        agg_dict = {
                            'Total': ['sum', 'count', 'mean'],
                            'User': ['nunique'],
                        }
                        
                        # Add optional columns only if they exist
                        if 'Week Number' in filtered_df_manager.columns:
                            agg_dict['Week Number'] = 'nunique'
                        if 'Month' in filtered_df_manager.columns:
                            agg_dict['Month'] = 'nunique'
                        if 'Billing type' in filtered_df_manager.columns:
                            agg_dict['Billing type'] = 'nunique'
                        if 'Category' in filtered_df_manager.columns:
                            agg_dict['Category'] = 'nunique'
                        if 'Business Unit' in filtered_df_manager.columns:
                            agg_dict['Business Unit'] = 'nunique'
                        
                        manager_comprehensive = filtered_df_manager.groupby('Manager').agg(agg_dict).round(2)
                        
                        # Flatten column names for management insights
                        if 'Month' in filtered_df_manager.columns and 'Week Number' in filtered_df_manager.columns:
                            manager_comprehensive.columns = [
                                'Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Team Size', 
                                'Active Weeks', 'Active Months', 'Billing Types', 'Categories', 'Business Units'
                            ]
                        elif 'Week Number' in filtered_df_manager.columns:
                            base_cols = ['Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Team Size', 'Active Weeks']
                            extra_cols = []
                            if 'Billing type' in filtered_df_manager.columns:
                                extra_cols.append('Billing Types')
                            if 'Category' in filtered_df_manager.columns:
                                extra_cols.append('Categories')
                            if 'Business Unit' in filtered_df_manager.columns:
                                extra_cols.append('Business Units')
                            manager_comprehensive.columns = base_cols + extra_cols
                        else:
                            base_cols = ['Total Hours', 'Total Entries', 'Avg Hours per Entry', 'Team Size']
                            extra_cols = []
                            if 'Billing type' in filtered_df_manager.columns:
                                extra_cols.append('Billing Types')
                            if 'Category' in filtered_df_manager.columns:
                                extra_cols.append('Categories')
                            if 'Business Unit' in filtered_df_manager.columns:
                                extra_cols.append('Business Units')
                            manager_comprehensive.columns = base_cols + extra_cols
                        
                        manager_comprehensive = manager_comprehensive.reset_index()
                        
                        # Add management-focused calculated metrics
                        manager_comprehensive['Hours per Team Member'] = (manager_comprehensive['Total Hours'] / manager_comprehensive['Team Size']).round(1)
                        manager_comprehensive['% of Total Business'] = (manager_comprehensive['Total Hours'] / manager_comprehensive['Total Hours'].sum() * 100).round(1)
                        manager_comprehensive['Team Productivity'] = (manager_comprehensive['Total Hours'] / manager_comprehensive['Total Entries']).round(1)
                        manager_comprehensive['Avg Hours per Entry'] = (manager_comprehensive['Total Hours'] / manager_comprehensive['Total Entries']).round(2)
                        manager_comprehensive['Entry Rate per Member'] = (manager_comprehensive['Total Entries'] / manager_comprehensive['Team Size']).round(1)
                        manager_comprehensive['Leadership Rank'] = manager_comprehensive['Total Hours'].rank(method='dense', ascending=False).astype(int)
                        manager_comprehensive['Productivity Rank'] = manager_comprehensive['Hours per Team Member'].rank(method='dense', ascending=False).astype(int)
                        manager_comprehensive['Team Efficiency Score'] = ((manager_comprehensive['Total Hours'] / manager_comprehensive['Total Hours'].max()) * 100).round(1)
                        
                        # Manager Performance Classification
                        manager_comprehensive['Leadership Priority'] = manager_comprehensive['% of Total Business'].apply(
                            lambda x: '🌟 Strategic Leader' if x >= 20 else '🎯 Key Manager' if x >= 10 else '👥 Team Manager'
                        )
                        manager_comprehensive['Team Scale'] = manager_comprehensive['Team Size'].apply(
                            lambda x: '🏢 Large Team' if x >= 15 else '👥 Medium Team' if x >= 8 else '👤 Small Team'
                        )
                        manager_comprehensive['Performance Status'] = manager_comprehensive.apply(
                            lambda row: '🏆 Outstanding' if row['Hours per Team Member'] >= manager_comprehensive['Hours per Team Member'].quantile(0.8) and row['% of Total Business'] >= 15
                            else '⭐ Excellent' if row['Hours per Team Member'] >= manager_comprehensive['Hours per Team Member'].quantile(0.6)
                            else '✅ Good' if row['Hours per Team Member'] >= manager_comprehensive['Hours per Team Member'].mean()
                            else '⚠️ Needs Support' if row['Hours per Team Member'] < manager_comprehensive['Hours per Team Member'].quantile(0.3)
                            else '📊 Average', axis=1
                        )
                        
                        # Add Activity Level based on available data
                        if 'Active Weeks' in manager_comprehensive.columns:
                            manager_comprehensive['Team Activity'] = manager_comprehensive['Active Weeks'].apply(
                                lambda x: '🔥 Highly Active' if x >= 8 else '📈 Active' if x >= 4 else '📊 Moderate'
                            )
                        else:
                            # Use Total Entries as a proxy for activity level
                            manager_comprehensive['Team Activity'] = manager_comprehensive['Total Entries'].apply(
                                lambda x: '🔥 Highly Active' if x >= 200 else '📈 Active' if x >= 50 else '📊 Moderate'
                            )
                        
                        # Add Diversity Metrics if available
                        if 'Billing Types' in manager_comprehensive.columns:
                            manager_comprehensive['Portfolio Diversity'] = manager_comprehensive['Billing Types'].apply(
                                lambda x: '🎯 Specialized' if x <= 2 else '🔄 Balanced' if x <= 5 else '🌐 Diversified'
                            )
                        
                        # Create a management-focused summary table with enhanced information
                        available_columns = ['Manager', 'Leadership Rank', 'Total Hours', '% of Total Business', 'Team Size', 
                                           'Hours per Team Member', 'Productivity Rank', 'Total Entries', 'Entry Rate per Member']
                        
                        # Add optional columns if they exist
                        optional_columns = ['Team Efficiency Score', 'Leadership Priority', 'Team Scale', 
                                          'Performance Status', 'Team Activity']
                        
                        if 'Portfolio Diversity' in manager_comprehensive.columns:
                            optional_columns.append('Portfolio Diversity')
                        
                        management_summary_manager = manager_comprehensive[available_columns + optional_columns].sort_values('Total Hours', ascending=False)
                        
                        # Key metrics dashboard
                        col1, col2, col3, col4, col5 = st.columns(5)
                        
                        total_managers = len(management_summary_manager)
                        total_hours_all_mgr = management_summary_manager['Total Hours'].sum()
                        avg_team_productivity = management_summary_manager['Hours per Team Member'].mean()
                        total_team_members = management_summary_manager['Team Size'].sum()
                        top_manager = management_summary_manager.iloc[0]['Manager']  # First row is highest due to sorting
                        
                        with col1:
                            st.metric("👨‍💼 Managers", total_managers)
                        with col2:
                            st.metric("⏰ Total Managed Hours", f"{total_hours_all_mgr:,.0f}")
                        with col3:
                            st.metric("📈 Avg Team Productivity", f"{avg_team_productivity:.1f} hrs/member")
                        with col4:
                            st.metric("👥 Total Team Members", f"{total_team_members:,}")
                        with col5:
                            st.metric("🏆 Top Manager", top_manager[:12] + "..." if len(top_manager) > 12 else top_manager)
                        
                        # === ENHANCED MANAGEMENT INSIGHTS TABLE ===
                        st.markdown("---")
                        st.subheader("📋 Comprehensive Manager Dashboard - Leadership Performance")
                        
                        # Display table with enhanced information
                        st.markdown("**👨‍💼 Complete Manager Analysis with Leadership Intelligence Metrics**")
                        
                        # Create tabs for different views of the data
                        mgr_tab1, mgr_tab2, mgr_tab3, mgr_tab4 = st.tabs(["🎯 Leadership Overview", "📊 Team Performance", "🏢 Management Metrics", "🔍 Detailed Analysis"])
                        
                        with mgr_tab1:
                            # Core leadership view
                            leadership_view = management_summary_manager[[
                                'Manager', 'Leadership Rank', 'Total Hours', '% of Total Business', 
                                'Team Size', 'Hours per Team Member', 'Leadership Priority', 'Performance Status'
                            ]].copy()
                            
                            st.dataframe(
                                leadership_view.style.format({
                                    'Total Hours': '{:,.0f}',
                                    '% of Total Business': '{:.1f}%',
                                    'Hours per Team Member': '{:.1f}',
                                    'Team Size': '{:,.0f}',
                                    'Leadership Rank': '#{:.0f}'
                                }).background_gradient(subset=['Total Hours', '% of Total Business', 'Hours per Team Member'], cmap='RdYlGn'),
                                use_container_width=True,
                                height=400
                            )
                        
                        with mgr_tab2:
                            # Team performance and productivity metrics
                            team_performance_view = management_summary_manager[[
                                'Manager', 'Productivity Rank', 'Hours per Team Member', 'Total Entries', 
                                'Entry Rate per Member', 'Team Efficiency Score', 'Team Scale', 'Team Activity'
                            ]].copy()
                            
                            st.dataframe(
                                team_performance_view.style.format({
                                    'Hours per Team Member': '{:.1f}',
                                    'Total Entries': '{:,.0f}',
                                    'Entry Rate per Member': '{:.1f}',
                                    'Team Efficiency Score': '{:.1f}%',
                                    'Productivity Rank': '#{:.0f}'
                                }).background_gradient(subset=['Hours per Team Member', 'Team Efficiency Score', 'Entry Rate per Member'], cmap='RdYlGn'),
                                use_container_width=True,
                                height=400
                            )
                        
                        with mgr_tab3:
                            # Management and diversity metrics
                            mgmt_cols = ['Manager', 'Team Size', 'Leadership Priority', 'Team Scale', 'Performance Status']
                            if 'Portfolio Diversity' in management_summary_manager.columns:
                                mgmt_cols.append('Portfolio Diversity')
                            
                            management_view = management_summary_manager[mgmt_cols].copy()
                            
                            st.dataframe(
                                management_view.style.format({
                                    'Team Size': '{:,.0f}'
                                }),
                                use_container_width=True,
                                height=400
                            )
                        
                        with mgr_tab4:
                            # Complete detailed analysis
                            st.dataframe(
                                management_summary_manager.style.format({
                                    'Total Hours': '{:,.0f}',
                                    '% of Total Business': '{:.1f}%',
                                    'Hours per Team Member': '{:.1f}',
                                    'Team Size': '{:,.0f}',
                                    'Total Entries': '{:,.0f}',
                                    'Entry Rate per Member': '{:.1f}',
                                    'Team Efficiency Score': '{:.1f}%',
                                    'Leadership Rank': '#{:.0f}',
                                    'Productivity Rank': '#{:.0f}'
                                }).background_gradient(subset=['Total Hours', 'Hours per Team Member', 'Team Efficiency Score'], cmap='RdYlGn'),
                                use_container_width=True,
                                height=500
                            )
                        
                        # === LEADERSHIP INSIGHTS SUMMARY ===
                        st.markdown("---")
                        st.subheader("💡 Leadership & Management Insights")
                        
                        insights_col1, insights_col2, insights_col3 = st.columns(3)
                        
                        with insights_col1:
                            st.markdown("#### 🏆 **Top Leaders**")
                            top_3_managers = management_summary_manager.head(3)
                            for idx, (_, row) in enumerate(top_3_managers.iterrows(), 1):
                                st.write(f"**{idx}. {row['Manager']}**")
                                st.write(f"   📊 {row['Total Hours']:,.0f} hours ({row['% of Total Business']:.1f}%)")
                                st.write(f"   👥 {row['Team Size']} team members | ⚡ {row['Hours per Team Member']:.1f} hrs/member")
                                st.write(f"   🎯 {row['Performance Status']} | {row['Leadership Priority']}")
                        
                        with insights_col2:
                            st.markdown("#### ⭐ **Productivity Champions**")
                            productivity_leaders = management_summary_manager.nsmallest(3, 'Productivity Rank')
                            for idx, (_, row) in enumerate(productivity_leaders.iterrows(), 1):
                                st.write(f"**{idx}. {row['Manager']}**")
                                st.write(f"   ⚡ {row['Hours per Team Member']:.1f} hrs/member (Rank #{row['Productivity Rank']:.0f})")
                                st.write(f"   📋 {row['Entry Rate per Member']:.1f} entries/member")
                                st.write(f"   🎯 {row['Team Efficiency Score']:.1f}% efficiency")
                        
                        with insights_col3:
                            st.markdown("#### 🎯 **Management Focus Areas**")
                            needs_support = management_summary_manager[
                                management_summary_manager['Performance Status'].isin(['⚠️ Needs Support'])
                            ]
                            if not needs_support.empty:
                                st.write("**📈 Development Opportunities:**")
                                for _, row in needs_support.head(3).iterrows():
                                    st.write(f"• **{row['Manager']}**")
                                    st.write(f"  👥 {row['Team Size']} members | {row['Hours per Team Member']:.1f} hrs/member")
                                    st.write(f"  💡 Leadership development focus")
                            else:
                                st.success("✅ All managers performing excellently!")
                                
                                # Show growth opportunities
                                st.markdown("**🚀 Growth Opportunities:**")
                                small_teams = management_summary_manager[
                                    management_summary_manager['Team Scale'] == '👤 Small Team'
                                ]
                                if not small_teams.empty:
                                    for _, row in small_teams.head(2).iterrows():
                                        st.write(f"• **{row['Manager']}**: Team expansion potential")
                                else:
                                    st.write("Optimal team scaling achieved!")
                        
                        # === TEAM COMPOSITION ANALYSIS ===
                        st.markdown("---")
                        st.subheader("📊 Team Composition & Leadership Analysis")
                        
                        comp_col1, comp_col2 = st.columns(2)
                        
                        with comp_col1:
                            # Team size distribution
                            fig_team_size = px.scatter(
                                management_summary_manager,
                                x='Team Size',
                                y='Hours per Team Member',
                                size='Total Hours',
                                color='Performance Status',
                                color_discrete_map={
                                    '🏆 Outstanding': '#FFD700',
                                    '⭐ Excellent': '#32CD32',
                                    '✅ Good': '#87CEEB', 
                                    '📊 Average': '#DDA0DD',
                                    '⚠️ Needs Support': '#FF6347'
                                },
                                hover_name='Manager',
                                title="👥 Team Size vs Productivity Analysis",
                                hover_data=['% of Total Business', 'Leadership Priority']
                            )
                            fig_team_size.update_layout(height=500)
                            st.plotly_chart(fig_team_size, use_container_width=True)
                        
                        with comp_col2:
                            # Leadership priority distribution
                            priority_dist = management_summary_manager['Leadership Priority'].value_counts().reset_index()
                            priority_dist.columns = ['Leadership Level', 'Count']
                            
                            fig_leadership = px.pie(
                                priority_dist,
                                values='Count',
                                names='Leadership Level',
                                title="🎯 Leadership Distribution",
                                color_discrete_map={
                                    '🌟 Strategic Leader': '#FF6B6B',
                                    '🎯 Key Manager': '#4ECDC4',
                                    '👥 Team Manager': '#45B7D1'
                                }
                            )
                            fig_leadership.update_layout(height=500, showlegend=True)
                            st.plotly_chart(fig_leadership, use_container_width=True)
                        
                        # === EXPORT SECTION ===
                        st.markdown("---")
                        st.subheader("📥 Export & Download")
                        
                        col_export1, col_export2, col_export3 = st.columns(3)
                        
                        with col_export1:
                            if st.button("📊 Download Leadership Dashboard", key="download_complete_manager"):
                                csv_complete = management_summary_manager.to_csv(index=False)
                                st.download_button(
                                    label="📊 Download Leadership Dashboard",
                                    data=csv_complete,
                                    file_name="manager_leadership_dashboard.csv",
                                    mime="text/csv"
                                )
                        
                        with col_export2:
                            if st.button("🎯 Download Performance Metrics", key="download_performance_manager"):
                                performance_data = management_summary_manager[['Manager', 'Total Hours', 'Team Size', 'Hours per Team Member', '% of Total Business', 'Performance Status']]
                                csv_performance = performance_data.to_csv(index=False)
                                st.download_button(
                                    label="🎯 Download Performance Metrics",
                                    data=csv_performance,
                                    file_name="manager_performance_metrics.csv",
                                    mime="text/csv"
                                )
                        
                        with col_export3:
                            if st.button("👥 Download Team Analysis", key="download_team_manager"):
                                team_data = management_summary_manager[['Manager', 'Team Size', 'Team Scale', 'Team Activity', 'Entry Rate per Member', 'Leadership Priority']]
                                csv_team = team_data.to_csv(index=False)
                                st.download_button(
                                    label="👥 Download Team Analysis",
                                    data=csv_team,
                                    file_name="manager_team_analysis.csv",
                                    mime="text/csv"
                                )
                    
                    else:
                        st.warning("⚠️ No manager data available for analysis with current filters.")
                        st.info("Please adjust your filter selections to include data with manager information.")
                
                else:
                    st.error("⚠️ Required columns 'Manager' and/or 'Total' not found in the data. Please ensure your Excel file contains these columns for manager analysis.")
                    
            except Exception as e:
                st.error(f"❌ Error loading default file for manager analysis: {str(e)}")
        else:
            st.warning(f"⚠️ Default file '{default_file}' not found. Please upload an Excel file for manager analysis.")
    
    else:
        # Handle uploaded file for manager analysis
        st.info("📁 Please upload an Excel file to perform manager analysis.")
        # You can add similar logic here for uploaded files if needed

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 20px;">
    <p>🏠 AS/IS Billable Resources Dashboard | Professional Time Tracking & Utilization Analysis</p>
</div>
""", unsafe_allow_html=True)