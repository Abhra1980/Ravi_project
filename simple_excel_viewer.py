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
    ["📊 Data View", "📈 Billable/Non-Billable Analysis"]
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
    
    # Initialize with full dataset
    current_filtered_df = df.copy()
    
    # Create Year field for filtering if not exists
    if 'Week starts on' in df.columns and 'Year' not in df.columns:
        try:
            df['Year'] = pd.to_datetime(df['Week starts on'], errors='coerce').dt.year
            current_filtered_df['Year'] = df['Year']
        except Exception:
            pass
    
    st.sidebar.markdown("---")
    st.sidebar.header("🔍 Cascading Filters")
    
    # 1. Filter by Year (first level)
    if 'Year' in df.columns:
        st.sidebar.subheader("📅 Filter by Year:")
        available_years = sorted(current_filtered_df['Year'].dropna().unique().tolist())
        
        all_years = st.sidebar.checkbox("All Years ✕", value=True, key=f"all_years{key_suffix}")
        if all_years:
            selected_years = available_years
        else:
            selected_years = st.sidebar.multiselect(
                "Select specific years:", 
                available_years, 
                default=[], 
                key=f"year_filter{key_suffix}"
            )
        
        # Apply year filter for cascading
        if selected_years:
            current_filtered_df = current_filtered_df[current_filtered_df['Year'].isin(selected_years)]
    
    # 2. Filter by Month (second level - cascaded from Year)
    if 'Month' in df.columns:
        st.sidebar.subheader("📅 Filter by Month:")
        available_months = sorted(current_filtered_df['Month'].dropna().unique().tolist())
        
        all_months = st.sidebar.checkbox("All Months ✕", value=True, key=f"all_months{key_suffix}")
        if all_months:
            selected_months = available_months
        else:
            selected_months = st.sidebar.multiselect(
                "Select specific months:", 
                available_months, 
                default=[], 
                key=f"month_filter{key_suffix}"
            )
        
        # Apply month filter for cascading
        if selected_months:
            current_filtered_df = current_filtered_df[current_filtered_df['Month'].isin(selected_months)]
    
    # 3. Filter by Week Number (third level - cascaded from Year + Month)
    if 'Week Number' in df.columns:
        st.sidebar.subheader("📊 Filter by Week Number:")
        available_weeks = sorted(current_filtered_df['Week Number'].dropna().unique().tolist())
        
        all_weeks = st.sidebar.checkbox("All Weeks ✕", value=True, key=f"all_weeks{key_suffix}")
        if all_weeks:
            selected_weeks = available_weeks
        else:
            selected_weeks = st.sidebar.multiselect(
                "Select specific weeks:", 
                available_weeks, 
                default=[], 
                key=f"week_filter{key_suffix}"
            )
        
        # Apply week filter for cascading
        if selected_weeks:
            current_filtered_df = current_filtered_df[current_filtered_df['Week Number'].isin(selected_weeks)]
    
    # 4. Filter by User (fourth level - cascaded from previous filters)
    if 'User' in df.columns:
        st.sidebar.subheader("👤 Filter by User:")
        available_users = sorted(current_filtered_df['User'].dropna().unique().tolist())
        
        all_users = st.sidebar.checkbox("All Users ✕", value=True, key=f"all_users{key_suffix}")
        if all_users:
            selected_users = available_users
        else:
            selected_users = st.sidebar.multiselect(
                "Select specific users:", 
                available_users, 
                default=[], 
                key=f"user_filter{key_suffix}"
            )
        
        # Apply user filter for cascading
        if selected_users:
            current_filtered_df = current_filtered_df[current_filtered_df['User'].isin(selected_users)]
    
    # 5. Filter by Type (fifth level - cascaded from all previous filters)
    if 'Type' in df.columns:
        st.sidebar.subheader("🏷️ Filter by Type:")
        available_types = sorted(current_filtered_df['Type'].dropna().unique().tolist())
        
        all_types = st.sidebar.checkbox("All Types ✕", value=True, key=f"all_types{key_suffix}")
        if all_types:
            selected_types = available_types
        else:
            selected_types = st.sidebar.multiselect(
                "Select specific types:", 
                available_types, 
                default=[], 
                key=f"type_filter{key_suffix}"
            )
        
        # Apply type filter for cascading
        if selected_types:
            current_filtered_df = current_filtered_df[current_filtered_df['Type'].isin(selected_types)]
    
    # 6. Filter by Billing Type (sixth level)
    if 'Billing type' in df.columns:
        st.sidebar.subheader("💰 Filter by Billing Type:")
        available_billing_types = sorted(current_filtered_df['Billing type'].dropna().unique().tolist())
        
        all_billing_types = st.sidebar.checkbox("All Billing Types ✕", value=True, key=f"all_billing_types{key_suffix}")
        if all_billing_types:
            selected_billing_types = available_billing_types
        else:
            selected_billing_types = st.sidebar.multiselect(
                "Select specific billing types:", 
                available_billing_types, 
                default=[], 
                key=f"billing_type_filter{key_suffix}"
            )
        
        # Apply billing type filter for cascading
        if selected_billing_types:
            current_filtered_df = current_filtered_df[current_filtered_df['Billing type'].isin(selected_billing_types)]
    
    # 7. Filter by Category (seventh level)
    if 'Category' in df.columns:
        st.sidebar.subheader("📂 Filter by Category:")
        available_categories = sorted(current_filtered_df['Category'].dropna().unique().tolist())
        
        all_categories = st.sidebar.checkbox("All Categories ✕", value=True, key=f"all_categories{key_suffix}")
        if all_categories:
            selected_categories = available_categories
        else:
            selected_categories = st.sidebar.multiselect(
                "Select specific categories:", 
                available_categories, 
                default=[], 
                key=f"category_filter{key_suffix}"
            )
        
        # Apply category filter for cascading
        if selected_categories:
            current_filtered_df = current_filtered_df[current_filtered_df['Category'].isin(selected_categories)]
    
    # 8. Filter by Manager (eighth level)
    if 'Manager' in df.columns:
        st.sidebar.subheader("👨‍💼 Filter by Manager:")
        available_managers = sorted(current_filtered_df['Manager'].dropna().unique().tolist())
        
        all_managers = st.sidebar.checkbox("All Managers ✕", value=True, key=f"all_managers{key_suffix}")
        if all_managers:
            selected_managers = available_managers
        else:
            selected_managers = st.sidebar.multiselect(
                "Select specific managers:", 
                available_managers, 
                default=[], 
                key=f"manager_filter{key_suffix}"
            )
        
        # Apply manager filter for cascading
        if selected_managers:
            current_filtered_df = current_filtered_df[current_filtered_df['Manager'].isin(selected_managers)]
    
    # 9. Filter by Delivery Lead (ninth level)
    if 'Delivery Lead' in df.columns:
        st.sidebar.subheader("🎯 Filter by Delivery Lead:")
        available_delivery_leads = sorted(current_filtered_df['Delivery Lead'].dropna().unique().tolist())
        
        all_delivery_leads = st.sidebar.checkbox("All Delivery Leads ✕", value=True, key=f"all_delivery_leads{key_suffix}")
        if all_delivery_leads:
            selected_delivery_leads = available_delivery_leads
        else:
            selected_delivery_leads = st.sidebar.multiselect(
                "Select specific delivery leads:", 
                available_delivery_leads, 
                default=[], 
                key=f"delivery_lead_filter{key_suffix}"
            )
        
        # Apply delivery lead filter for cascading
        if selected_delivery_leads:
            current_filtered_df = current_filtered_df[current_filtered_df['Delivery Lead'].isin(selected_delivery_leads)]
    
    # 10. Filter by Business Unit (tenth level)
    if 'Business Unit' in df.columns:
        st.sidebar.subheader("🏢 Filter by Business Unit:")
        available_business_units = sorted(current_filtered_df['Business Unit'].dropna().unique().tolist())
        
        all_business_units = st.sidebar.checkbox("All Business Units ✕", value=True, key=f"all_business_units{key_suffix}")
        if all_business_units:
            selected_business_units = available_business_units
        else:
            selected_business_units = st.sidebar.multiselect(
                "Select specific business units:", 
                available_business_units, 
                default=[], 
                key=f"business_unit_filter{key_suffix}"
            )
        
        # Apply business unit filter for cascading
        if selected_business_units:
            current_filtered_df = current_filtered_df[current_filtered_df['Business Unit'].isin(selected_business_units)]
    
    # 11. Filter by Organizational Unit (eleventh level)
    if 'Organizational Unit' in df.columns:
        st.sidebar.subheader("🏛️ Filter by Organizational Unit:")
        available_org_units = sorted(current_filtered_df['Organizational Unit'].dropna().unique().tolist())
        
        all_org_units = st.sidebar.checkbox("All Organizational Units ✕", value=True, key=f"all_org_units{key_suffix}")
        if all_org_units:
            selected_org_units = available_org_units
        else:
            selected_org_units = st.sidebar.multiselect(
                "Select specific organizational units:", 
                available_org_units, 
                default=[], 
                key=f"org_unit_filter{key_suffix}"
            )
        
        # Apply organizational unit filter for cascading
        if selected_org_units:
            current_filtered_df = current_filtered_df[current_filtered_df['Organizational Unit'].isin(selected_org_units)]
    
    # 12. Filter by State (twelfth level)
    if 'State' in df.columns:
        st.sidebar.subheader("📍 Filter by State:")
        available_states = sorted(current_filtered_df['State'].dropna().unique().tolist())
        
        all_states = st.sidebar.checkbox("All States ✕", value=True, key=f"all_states{key_suffix}")
        if all_states:
            selected_states = available_states
        else:
            selected_states = st.sidebar.multiselect(
                "Select specific states:", 
                available_states, 
                default=[], 
                key=f"state_filter{key_suffix}"
            )
        
        # Apply state filter for cascading
        if selected_states:
            current_filtered_df = current_filtered_df[current_filtered_df['State'].isin(selected_states)]
    
    # 13. Filter by Service Line (thirteenth level)
    if 'Service Line' in df.columns:
        st.sidebar.subheader("🔧 Filter by Service Line:")
        available_service_lines = sorted(current_filtered_df['Service Line'].dropna().unique().tolist())
        
        all_service_lines = st.sidebar.checkbox("All Service Lines ✕", value=True, key=f"all_service_lines{key_suffix}")
        if all_service_lines:
            selected_service_lines = available_service_lines
        else:
            selected_service_lines = st.sidebar.multiselect(
                "Select specific service lines:", 
                available_service_lines, 
                default=[], 
                key=f"service_line_filter{key_suffix}"
            )
        
        # Apply service line filter for cascading
        if selected_service_lines:
            current_filtered_df = current_filtered_df[current_filtered_df['Service Line'].isin(selected_service_lines)]
    
    # 14. Filter by Project Type (fourteenth level)
    if 'Project type' in df.columns:
        st.sidebar.subheader("📋 Filter by Project Type:")
        available_project_types = sorted(current_filtered_df['Project type'].dropna().unique().tolist())
        
        all_project_types = st.sidebar.checkbox("All Project Types ✕", value=True, key=f"all_project_types{key_suffix}")
        if all_project_types:
            selected_project_types = available_project_types
        else:
            selected_project_types = st.sidebar.multiselect(
                "Select specific project types:", 
                available_project_types, 
                default=[], 
                key=f"project_type_filter{key_suffix}"
            )
        
        # Apply project type filter for cascading
        if selected_project_types:
            current_filtered_df = current_filtered_df[current_filtered_df['Project type'].isin(selected_project_types)]
    
    # 15. Filter by Primary Role (fifteenth level - final filter)
    if 'Primary Role' in df.columns:
        st.sidebar.subheader("👤 Filter by Primary Role:")
        available_primary_roles = sorted(current_filtered_df['Primary Role'].dropna().unique().tolist())
        
        all_primary_roles = st.sidebar.checkbox("All Primary Roles ✕", value=True, key=f"all_primary_roles{key_suffix}")
        if all_primary_roles:
            selected_primary_roles = available_primary_roles
        else:
            selected_primary_roles = st.sidebar.multiselect(
                "Select specific primary roles:", 
                available_primary_roles, 
                default=[], 
                key=f"primary_role_filter{key_suffix}"
            )
        
        # Apply primary role filter (final filter)
        if selected_primary_roles:
            current_filtered_df = current_filtered_df[current_filtered_df['Primary Role'].isin(selected_primary_roles)]
    
    # Show filter summary
    total_records = len(df)
    filtered_records = len(current_filtered_df)
    st.sidebar.markdown("---")
    st.sidebar.markdown("📊 **Filter Summary**")
    st.sidebar.write(f"**Total Records:** {total_records:,}")
    st.sidebar.write(f"**Filtered Records:** {filtered_records:,}")
    st.sidebar.write(f"**Filtered:** {((filtered_records/total_records)*100):.1f}%")
    
    return current_filtered_df

# Load data function (shared between pages)
def load_and_process_data(file_source, sheet_name=None):
    """Load and process data with Month field creation"""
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
    
    # Create Month field based on "Week starts on" column
    if 'Week starts on' in df.columns:
        try:
            df['Week starts on'] = pd.to_datetime(df['Week starts on'], errors='coerce')
            df['Month'] = df['Week starts on'].dt.strftime('%B')
            
            # Reorder columns to place Month after Week Number
            if 'Week Number' in df.columns:
                cols = df.columns.tolist()
                if 'Month' in cols:
                    cols.remove('Month')
                week_num_idx = cols.index('Week Number')
                cols.insert(week_num_idx + 1, 'Month')
                df = df[cols]
        except Exception:
            pass
    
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

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 20px;">
    <p>🏠 AS/IS Billable Resources Dashboard | Professional Time Tracking & Utilization Analysis</p>
</div>
""", unsafe_allow_html=True)