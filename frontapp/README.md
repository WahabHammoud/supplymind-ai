# SupplyMind AI Frontend

A modern React frontend for the SupplyMind AI supply chain management system.

## Features

- **Dashboard**: Real-time overview of key metrics and KPIs
- **Inventory Management**: 
  - Product catalog management
  - Supplier relationship management  
  - Warehouse location management
  - Stock level monitoring and alerts
- **Risk Analytics**: 
  - AI-powered anomaly detection
  - Risk event tracking and mitigation
  - Supplier performance KPIs
- **Orders Management**:
  - Purchase order management
  - Sales order management
  - Order lifecycle tracking
- **AI Copilot**: Intelligent assistant for supply chain queries

## Technology Stack

- **React 18** with TypeScript
- **Tailwind CSS** for modern, responsive design
- **React Router** for navigation
- **Axios** for API communication
- **Heroicons** for consistent iconography
- **React Query** for efficient data fetching

## Project Structure

```
src/
├── components/
│   ├── Layout.tsx          # Main application layout with navigation
│   └── PrivateRoute.tsx    # Authentication wrapper
├── contexts/
│   └── AuthContext.tsx     # Authentication state management
├── pages/
│   ├── Dashboard.tsx          # Main dashboard with metrics
│   ├── Login.tsx              # Authentication page
│   ├── Copilot.tsx            # AI assistant interface
│   ├── Inventory/
│   │   ├── InventoryOverview.tsx
│   │   ├── Products.tsx
│   │   ├── Suppliers.tsx
│   │   └── Warehouses.tsx
│   ├── Risk/
│   │   ├── RiskAnalytics.tsx
│   │   ├── Anomalies.tsx
│   │   └── SupplierKPIs.tsx
│   └── Orders/
│       ├── PurchaseOrders.tsx
│       └── SalesOrders.tsx
├── services/
│   ├── api.ts                 # Axios configuration with interceptors
│   ├── inventoryService.ts   # Inventory API calls
│   ├── riskService.ts        # Risk analytics API calls
│   └── dashboardService.ts   # Dashboard and orders API calls
├── types/
│   └── index.ts              # TypeScript type definitions
└── index.css                 # Tailwind CSS with custom components
```

## Getting Started

1. **Install dependencies**:
   ```bash
   cd frontapp
   npm install
   ```

2. **Environment setup**:
   Create a `.env` file with your API URL:
   ```
   REACT_APP_API_URL=http://localhost:8000/api
   ```

3. **Start development server**:
   ```bash
   npm start
   ```

4. **Access the application**:
   Open http://localhost:3000 in your browser

## API Integration

The frontend is designed to consume the SupplyMind AI backend API. All API calls are centralized in the `services/` directory and use the same TypeScript interfaces defined in `types/index.ts`.

## Key Features

- **Responsive Design**: Mobile-first approach with Tailwind CSS
- **Real-time Updates**: Live dashboard metrics and notifications
- **Type Safety**: Full TypeScript support throughout
- **Modern UI**: Clean, professional interface with consistent design system
- **Error Handling**: Comprehensive error handling with user feedback
- **Authentication**: Secure login system with token management

## Development Notes

- The application uses a proxy configuration to handle CORS with the backend
- All components are modular and reusable
- State management is handled through React Context API
- The UI follows accessibility best practices

This frontend provides a complete user interface for managing all aspects of the supply chain, from inventory tracking to risk analysis and order management.
