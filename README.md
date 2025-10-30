# 🏠 AS/IS Billable Resources Dashboard

A comprehensive **Streamlit-based analytics dashboard** for tracking and analyzing billable resources with advanced filtering, visualizations, and performance metrics.

![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-red)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## 🚀 Features

### 📊 **Multi-Page Dashboard**
- **Data View**: Complete data exploration with interactive visualizations
- **Billable/Non-Billable Analysis**: Employee utilization analysis with performance metrics

### 🔍 **Advanced Filtering System**
**15 Cascading Filters** that work hierarchically:
1. 📅 **Year** - Time-based filtering
2. 📅 **Month** - Monthly breakdown
3. 📊 **Week Number** - Weekly analysis
4. 👤 **User** - Individual employee tracking
5. 🏷️ **Type** - Work type classification
6. 💰 **Billing Type** - Revenue categorization
7. 📂 **Category** - Task categorization
8. 👨‍💼 **Manager** - Management hierarchy
9. 🎯 **Delivery Lead** - Project leadership
10. 🏢 **Business Unit** - Organizational structure
11. 🏛️ **Organizational Unit** - Department breakdown
12. 📍 **State** - Geographic distribution
13. 🔧 **Service Line** - Service categorization
14. 📋 **Project Type** - Project classification
15. 👤 **Primary Role** - Role-based analysis

### 📈 **Comprehensive Analytics Tabs**

#### 💰 **Billing Analysis**
- Billing type and category breakdowns
- Revenue distribution analysis
- Performance metrics

#### 👥 **Team Analytics**
- Manager performance tracking
- Delivery lead analysis
- Team size and efficiency metrics

#### 🏢 **Organization View**
- Business unit analysis
- Organizational structure insights
- Geographic distribution

#### 🎯 **Service & Project Analysis**
- Service line performance
- Project type breakdown
- Primary role distribution

#### 📈 **Performance Metrics**
- Cross-functional performance matrix
- Time-based trends
- Efficiency dashboard
- **Performance Quadrant Analysis** with intelligent classification:
  - 🌟 High Productivity
  - 🎯 Efficient
  - ⚡ Active
  - 💡 Development Opportunity

#### 💳 **Dedicated Billing Type Analysis**
- **Complete statistical breakdown** (15+ metrics)
- **12+ advanced visualizations** including:
  - Enhanced pie charts with percentages
  - Efficiency scatter plots
  - Multi-dimensional radar charts
  - Activity heatmaps
  - Waterfall charts
- **Time-based trends** and **real-time insights**

### 📊 **Advanced Visualizations**
- **20+ Chart Types**: Pie, bar, scatter, line, treemap, sunburst, polar, 3D scatter, box plots, heatmaps, radar charts, and more
- **Professional Color Schemes**: Set3, Viridis, Plasma, RdYlGn, Rainbow palettes
- **Interactive Elements**: Hover information, zoom, pan, and filter capabilities

## 🛠️ Installation

### Prerequisites
- Python 3.11+
- Git

### Setup
1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/billable-resources-dashboard.git
   cd billable-resources-dashboard
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements_simple.txt
   ```

3. **Prepare your data**
   - Place your Excel file as `Report.xlsx` in the project root
   - Or upload any Excel file through the dashboard interface

4. **Run the application**
   ```bash
   streamlit run simple_excel_viewer.py
   ```

5. **Access the dashboard**
   - Open your browser and navigate to `http://localhost:8501`

## 📋 Data Requirements

Your Excel file should contain the following columns:
- `Week starts on` - Date field for time-based analysis
- `Week Number` - Numeric week identifier
- `User` - Employee names
- `Total` - Hours logged
- `Type` - Work classification (Billable/Non-Billable)
- `Billing type` - Revenue categorization
- `Category` - Task categories
- `Manager` - Management hierarchy
- `Delivery Lead` - Project leads
- `Business Unit` - Organizational units
- `Organizational Unit` - Department structure
- `State` - Geographic information
- `Service Line` - Service categories
- `Project type` - Project classification
- `Primary Role` - Employee roles

## 🎯 Key Capabilities

### 🔄 **Real-time Filtering**
All visualizations and tables update instantly when filters are applied, providing dynamic insights across your dataset.

### 📊 **Business Intelligence**
- **Utilization Calculation**: `(Billable Hours / Total Logged Hours) × 100`
- **Performance Quadrants**: Intelligent user classification based on productivity metrics
- **Efficiency Metrics**: Hours per person, team size analysis, cross-functional performance
- **Trend Analysis**: Time-based performance tracking and forecasting

### 📥 **Data Export**
- CSV downloads for all filtered data
- Specialized exports for billing analysis
- Summary statistics downloads

## 🏗️ Project Structure

```
billable-resources-dashboard/
├── simple_excel_viewer.py      # Main dashboard application
├── requirements_simple.txt     # Python dependencies
├── Report.xlsx                 # Sample data file
├── README.md                   # Project documentation
├── .gitignore                  # Git ignore rules
└── documentation/
    ├── cascading_filters_documentation.py
    ├── enhanced_visualizations_summary.py
    └── test_utilization_calculation.py
```

## 🚀 Usage Examples

### Basic Usage
```python
# The dashboard automatically loads Report.xlsx if present
# Navigate through different tabs for various analyses
# Use cascading filters to drill down into specific data segments
```

### Advanced Filtering
1. **Time-based Analysis**: Filter by Year → Month → Week
2. **Organizational Analysis**: Filter by Business Unit → Manager → User
3. **Service Analysis**: Filter by Service Line → Project Type → Primary Role

## 🔧 Customization

### Adding New Filters
Modify the `create_cascading_filters()` function in `simple_excel_viewer.py` to add additional filter dimensions.

### Custom Visualizations
Add new chart types in the respective tab sections using Plotly Express or Plotly Graph Objects.

### Metrics Calculation
Update the `create_utilization_analysis()` function to modify how utilization and efficiency metrics are calculated.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🛟 Support

For support, please open an issue in the GitHub repository or contact the development team.

## 🎉 Acknowledgments

- Built with [Streamlit](https://streamlit.io/) for the web framework
- Visualizations powered by [Plotly](https://plotly.com/)
- Data processing with [Pandas](https://pandas.pydata.org/)

---

**Happy Analyzing! 📊✨**