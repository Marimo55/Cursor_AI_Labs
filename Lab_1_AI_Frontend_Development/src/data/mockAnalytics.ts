/**
 * Mock analytics data for the data analytics dashboard
 */

export interface AnalyticsRecord {
  id: string;
  date: string;
  region: string;
  category: string;
  product: string;
  revenue: number;
  units: number;
  conversionRate: number;
}

export const mockAnalyticsData: AnalyticsRecord[] = [
  { id: "1", date: "2026-02-24", region: "North America", category: "Electronics", product: "Laptop Pro", revenue: 45200, units: 85, conversionRate: 4.2 },
  { id: "2", date: "2026-02-24", region: "Europe", category: "Electronics", product: "Wireless Headphones", revenue: 18900, units: 210, conversionRate: 3.8 },
  { id: "3", date: "2026-02-24", region: "Asia Pacific", category: "Software", product: "Cloud Suite", revenue: 67800, units: 340, conversionRate: 5.1 },
  { id: "4", date: "2026-02-23", region: "North America", category: "Accessories", product: "USB-C Hub", revenue: 12400, units: 310, conversionRate: 2.9 },
  { id: "5", date: "2026-02-23", region: "Europe", category: "Electronics", product: "Laptop Pro", revenue: 38900, units: 72, conversionRate: 4.0 },
  { id: "6", date: "2026-02-23", region: "Asia Pacific", category: "Electronics", product: "Smart Watch", revenue: 25600, units: 128, conversionRate: 4.5 },
  { id: "7", date: "2026-02-22", region: "North America", category: "Software", product: "Cloud Suite", revenue: 52100, units: 265, conversionRate: 4.8 },
  { id: "8", date: "2026-02-22", region: "Europe", category: "Accessories", product: "Phone Case", revenue: 8900, units: 445, conversionRate: 2.4 },
  { id: "9", date: "2026-02-22", region: "Asia Pacific", category: "Electronics", product: "Wireless Headphones", revenue: 22300, units: 248, conversionRate: 4.1 },
  { id: "10", date: "2026-02-21", region: "North America", category: "Electronics", product: "Smart Watch", revenue: 31200, units: 156, conversionRate: 3.9 },
];

export const mockKpis = {
  totalRevenue: 309500,
  revenueChange: 12.5,
  totalOrders: 2215,
  ordersChange: 8.3,
  avgOrderValue: 139.7,
  avgOrderChange: 3.2,
  conversionRate: 4.2,
  conversionChange: -0.5,
};

export const dateRangeOptions = [
  { value: "7d", label: "Last 7 days" },
  { value: "14d", label: "Last 14 days" },
  { value: "30d", label: "Last 30 days" },
  { value: "90d", label: "Last 90 days" },
  { value: "custom", label: "Custom range" },
];

export const regionOptions = ["All Regions", "North America", "Europe", "Asia Pacific"];
export const categoryOptions = ["All Categories", "Electronics", "Software", "Accessories"];
