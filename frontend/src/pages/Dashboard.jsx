import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { reportsAPI, medicinesAPI, purchasesAPI } from '../services/api';
import './Dashboard.css';

const Dashboard = () => {
    const { user, isAdmin } = useAuth();
    const [stats, setStats] = useState(null);
    const [lowStockMeds, setLowStockMeds] = useState([]);
    const [expiringMeds, setExpiringMeds] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadDashboardData();
    }, []);

    const loadDashboardData = async () => {
        try {
            const [statsRes, lowStockRes, expiringRes] = await Promise.all([
                reportsAPI.getDashboard(),
                medicinesAPI.getLowStock(),
                purchasesAPI.getExpiring()
            ]);

            setStats(statsRes.data);
            setLowStockMeds(lowStockRes.data.slice(0, 5));
            setExpiringMeds(expiringRes.data.slice(0, 5));
        } catch (error) {
            console.error('Error loading dashboard:', error);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="loading-container">
                <div className="spinner"></div>
                <p>Loading dashboard...</p>
            </div>
        );
    }

    return (
        <div className="dashboard">
            <div className="dashboard-header">
                <div>
                    <h1>Welcome back, {user?.E_FNAME}!</h1>
                    <p>Here's what's happening with your pharmacy today.</p>
                </div>
                <div className="header-actions">
                    <Link to="/sales" className="btn-primary">
                        <span>🛒</span> New Sale
                    </Link>
                </div>
            </div>

            <div className="stats-grid">
                <div className="stat-card stat-medicines">
                    <div className="stat-icon">💊</div>
                    <div className="stat-info">
                        <h3>{stats?.total_medicines || 0}</h3>
                        <p>Total Medicines</p>
                    </div>
                </div>

                <div className="stat-card stat-low-stock">
                    <div className="stat-icon">⚠️</div>
                    <div className="stat-info">
                        <h3>{stats?.low_stock_count || 0}</h3>
                        <p>Low Stock Items</p>
                    </div>
                </div>

                <div className="stat-card stat-expiring">
                    <div className="stat-icon">📅</div>
                    <div className="stat-info">
                        <h3>{stats?.expiring_soon_count || 0}</h3>
                        <p>Expiring Soon</p>
                    </div>
                </div>

                <div className="stat-card stat-today-sales">
                    <div className="stat-icon">📈</div>
                    <div className="stat-info">
                        <h3>{stats?.today_sales || 0}</h3>
                        <p>Today's Sales</p>
                    </div>
                </div>

                <div className="stat-card stat-revenue">
                    <div className="stat-icon">💰</div>
                    <div className="stat-info">
                        <h3>₹{parseFloat(stats?.today_revenue || 0).toFixed(2)}</h3>
                        <p>Today's Revenue</p>
                    </div>
                </div>

                {isAdmin() && (
                    <>
                        <div className="stat-card stat-employees">
                            <div className="stat-icon">👥</div>
                            <div className="stat-info">
                                <h3>{stats?.total_employees || 0}</h3>
                                <p>Employees</p>
                            </div>
                        </div>
                    </>
                )}
            </div>

            <div className="dashboard-grid">
                <div className="dashboard-card alerts-card">
                    <div className="card-header">
                        <h2>⚠️ Low Stock Alerts</h2>
                        <Link to="/medicines?low_stock=true">View All</Link>
                    </div>
                    <div className="card-content">
                        {lowStockMeds.length === 0 ? (
                            <p className="no-data">No low stock items! ✅</p>
                        ) : (
                            <table className="mini-table">
                                <thead>
                                    <tr>
                                        <th>Medicine</th>
                                        <th>Category</th>
                                        <th>Stock</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {lowStockMeds.map(med => (
                                        <tr key={med.MED_ID}>
                                            <td>{med.MED_NAME}</td>
                                            <td>{med.CATEGORY}</td>
                                            <td className={med.MED_QTY <= 20 ? 'critical' : 'warning'}>
                                                {med.MED_QTY}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        )}
                    </div>
                </div>

                <div className="dashboard-card expiry-card">
                    <div className="card-header">
                        <h2>📅 Expiry Alerts</h2>
                        {isAdmin() && <Link to="/reports">View Report</Link>}
                    </div>
                    <div className="card-content">
                        {expiringMeds.length === 0 ? (
                            <p className="no-data">No expiring items! ✅</p>
                        ) : (
                            <table className="mini-table">
                                <thead>
                                    <tr>
                                        <th>Medicine</th>
                                        <th>Expiry</th>
                                        <th>Status</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {expiringMeds.map((item, idx) => (
                                        <tr key={idx}>
                                            <td>{item.medicine_name}</td>
                                            <td>{new Date(item.EXP_DATE).toLocaleDateString()}</td>
                                            <td className={item.is_expired ? 'expired' : 'warning'}>
                                                {item.is_expired ? 'Expired' : `${item.days_until_expiry} days`}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        )}
                    </div>
                </div>
            </div>

            <div className="quick-actions">
                <h2>Quick Actions</h2>
                <div className="actions-grid">
                    <Link to="/medicines" className="action-card">
                        <span className="action-icon">💊</span>
                        <span>Manage Medicines</span>
                    </Link>
                    <Link to="/sales" className="action-card">
                        <span className="action-icon">🛒</span>
                        <span>Make a Sale</span>
                    </Link>
                    <Link to="/customers" className="action-card">
                        <span className="action-icon">👥</span>
                        <span>View Customers</span>
                    </Link>
                    {isAdmin() && (
                        <>
                            <Link to="/reports" className="action-card">
                                <span className="action-icon">📊</span>
                                <span>View Reports</span>
                            </Link>
                            <Link to="/users" className="action-card">
                                <span className="action-icon">👤</span>
                                <span>Manage Users</span>
                            </Link>
                        </>
                    )}
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
