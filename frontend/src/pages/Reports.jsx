import { useState, useEffect } from 'react';
import { reportsAPI } from '../services/api';
import './Reports.css';

const Reports = () => {
    const [activeTab, setActiveTab] = useState('sales');
    const [salesReport, setSalesReport] = useState(null);
    const [inventoryReport, setInventoryReport] = useState(null);
    const [expiryReport, setExpiryReport] = useState(null);
    const [loading, setLoading] = useState(false);
    const [startDate, setStartDate] = useState(() => {
        const d = new Date();
        d.setDate(d.getDate() - 30);
        return d.toISOString().split('T')[0];
    });
    const [endDate, setEndDate] = useState(new Date().toISOString().split('T')[0]);

    useEffect(() => {
        loadReport();
    }, [activeTab, startDate, endDate]);

    const loadReport = async () => {
        setLoading(true);
        try {
            switch (activeTab) {
                case 'sales':
                    const salesRes = await reportsAPI.getSales({ start_date: startDate, end_date: endDate });
                    setSalesReport(salesRes.data);
                    break;
                case 'inventory':
                    const invRes = await reportsAPI.getInventory();
                    setInventoryReport(invRes.data);
                    break;
                case 'expiry':
                    const expRes = await reportsAPI.getExpiry();
                    setExpiryReport(expRes.data);
                    break;
            }
        } catch (error) {
            console.error('Error loading report:', error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="page-container">
            <div className="page-header">
                <h1>📊 Reports</h1>
            </div>

            <div className="report-tabs">
                <button className={`tab ${activeTab === 'sales' ? 'active' : ''}`} onClick={() => setActiveTab('sales')}>
                    📈 Sales Report
                </button>
                <button className={`tab ${activeTab === 'inventory' ? 'active' : ''}`} onClick={() => setActiveTab('inventory')}>
                    📦 Inventory Report
                </button>
                <button className={`tab ${activeTab === 'expiry' ? 'active' : ''}`} onClick={() => setActiveTab('expiry')}>
                    ⏰ Expiry Report
                </button>
            </div>

            {activeTab === 'sales' && (
                <div className="date-filters">
                    <div className="filter-group">
                        <label>From:</label>
                        <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
                    </div>
                    <div className="filter-group">
                        <label>To:</label>
                        <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
                    </div>
                </div>
            )}

            {loading ? (
                <div className="loading-container"><div className="spinner"></div></div>
            ) : (
                <>
                    {/* Sales Report */}
                    {activeTab === 'sales' && salesReport && (
                        <div className="report-content">
                            <div className="report-summary">
                                <div className="summary-card">
                                    <h3>Total Sales</h3>
                                    <p className="big-number">{salesReport.total_sales}</p>
                                </div>
                                <div className="summary-card">
                                    <h3>Total Revenue</h3>
                                    <p className="big-number revenue">₹{parseFloat(salesReport.total_revenue).toFixed(2)}</p>
                                </div>
                                <div className="summary-card">
                                    <h3>Period</h3>
                                    <p>{salesReport.start_date} to {salesReport.end_date}</p>
                                </div>
                            </div>

                            <div className="table-container">
                                <table className="data-table">
                                    <thead>
                                        <tr>
                                            <th>Invoice #</th>
                                            <th>Date</th>
                                            <th>Customer</th>
                                            <th>Pharmacist</th>
                                            <th>Items</th>
                                            <th>Amount (₹)</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {salesReport.sales.map(s => (
                                            <tr key={s.SALE_ID}>
                                                <td>#{s.SALE_ID}</td>
                                                <td>{s.S_DATE}</td>
                                                <td>{s.customer_name}</td>
                                                <td>{s.employee_name}</td>
                                                <td>{s.items_count}</td>
                                                <td>₹{parseFloat(s.TOTAL_AMT || 0).toFixed(2)}</td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                                {salesReport.sales.length === 0 && <div className="no-data">No sales in this period</div>}
                            </div>
                        </div>
                    )}

                    {/* Inventory Report */}
                    {activeTab === 'inventory' && inventoryReport && (
                        <div className="report-content">
                            <div className="report-summary">
                                <div className="summary-card">
                                    <h3>Total Medicines</h3>
                                    <p className="big-number">{inventoryReport.total_medicines}</p>
                                </div>
                                <div className="summary-card">
                                    <h3>Stock Value</h3>
                                    <p className="big-number revenue">₹{parseFloat(inventoryReport.total_stock_value).toFixed(2)}</p>
                                </div>
                                <div className="summary-card warning">
                                    <h3>Low Stock Items</h3>
                                    <p className="big-number">{inventoryReport.low_stock_count}</p>
                                </div>
                            </div>

                            <div className="table-container">
                                <table className="data-table">
                                    <thead>
                                        <tr>
                                            <th>ID</th>
                                            <th>Medicine</th>
                                            <th>Category</th>
                                            <th>Stock</th>
                                            <th>Price</th>
                                            <th>Value</th>
                                            <th>Status</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {inventoryReport.medicines.map(m => (
                                            <tr key={m.MED_ID}>
                                                <td>{m.MED_ID}</td>
                                                <td>{m.MED_NAME}</td>
                                                <td>{m.CATEGORY}</td>
                                                <td>{m.MED_QTY}</td>
                                                <td>₹{parseFloat(m.MED_PRICE).toFixed(2)}</td>
                                                <td>₹{parseFloat(m.stock_value).toFixed(2)}</td>
                                                <td>
                                                    <span className={`badge ${m.is_low_stock ? 'badge-warning' : 'badge-success'}`}>
                                                        {m.is_low_stock ? 'Low' : 'OK'}
                                                    </span>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    )}

                    {/* Expiry Report */}
                    {activeTab === 'expiry' && expiryReport && (
                        <div className="report-content">
                            <div className="report-summary">
                                <div className="summary-card danger">
                                    <h3>Expired</h3>
                                    <p className="big-number">{expiryReport.expired_count}</p>
                                </div>
                                <div className="summary-card warning">
                                    <h3>Expiring Soon</h3>
                                    <p className="big-number">{expiryReport.expiring_soon_count}</p>
                                </div>
                            </div>

                            <div className="table-container">
                                <table className="data-table">
                                    <thead>
                                        <tr>
                                            <th>Purchase ID</th>
                                            <th>Medicine</th>
                                            <th>Supplier</th>
                                            <th>Quantity</th>
                                            <th>Expiry Date</th>
                                            <th>Days Left</th>
                                            <th>Status</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {expiryReport.purchases.map((p, idx) => (
                                            <tr key={idx}>
                                                <td>{p.P_ID}</td>
                                                <td>{p.medicine_name}</td>
                                                <td>{p.supplier_name}</td>
                                                <td>{p.P_QTY}</td>
                                                <td>{p.EXP_DATE}</td>
                                                <td>{p.days_until_expiry}</td>
                                                <td>
                                                    <span className={`badge ${p.status === 'expired' ? 'badge-error' :
                                                            p.status === 'expiring_soon' ? 'badge-warning' : 'badge-success'
                                                        }`}>
                                                        {p.status === 'expired' ? 'Expired' :
                                                            p.status === 'expiring_soon' ? 'Expiring' : 'OK'}
                                                    </span>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                                {expiryReport.purchases.length === 0 && <div className="no-data">No expiry alerts</div>}
                            </div>
                        </div>
                    )}
                </>
            )}
        </div>
    );
};

export default Reports;
