import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Navbar.css';

const Navbar = () => {
    const { user, logout, isAdmin } = useAuth();
    const navigate = useNavigate();
    const location = useLocation();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    const isActive = (path) => location.pathname === path;

    if (!user) return null;

    return (
        <nav className="navbar">
            <div className="navbar-brand">
                <Link to="/dashboard">
                    <span className="logo">💊</span>
                    <span className="brand-name">MediCore</span>
                </Link>
            </div>

            <div className="navbar-menu">
                <Link to="/dashboard" className={`nav-link ${isActive('/dashboard') ? 'active' : ''}`}>
                    <span className="nav-icon">📊</span>
                    Dashboard
                </Link>

                <Link to="/medicines" className={`nav-link ${isActive('/medicines') ? 'active' : ''}`}>
                    <span className="nav-icon">💊</span>
                    Medicines
                </Link>

                <Link to="/sales" className={`nav-link ${isActive('/sales') ? 'active' : ''}`}>
                    <span className="nav-icon">🛒</span>
                    Sales
                </Link>

                <Link to="/customers" className={`nav-link ${isActive('/customers') ? 'active' : ''}`}>
                    <span className="nav-icon">👥</span>
                    Customers
                </Link>

                {isAdmin() && (
                    <>
                        <Link to="/users" className={`nav-link ${isActive('/users') ? 'active' : ''}`}>
                            <span className="nav-icon">👤</span>
                            Users
                        </Link>

                        <Link to="/suppliers" className={`nav-link ${isActive('/suppliers') ? 'active' : ''}`}>
                            <span className="nav-icon">🏭</span>
                            Suppliers
                        </Link>

                        <Link to="/purchases" className={`nav-link ${isActive('/purchases') ? 'active' : ''}`}>
                            <span className="nav-icon">📦</span>
                            Purchases
                        </Link>

                        <Link to="/reports" className={`nav-link ${isActive('/reports') ? 'active' : ''}`}>
                            <span className="nav-icon">📈</span>
                            Reports
                        </Link>
                    </>
                )}
            </div>

            <div className="navbar-user">
                <div className="user-info">
                    <span className="user-name">{user.full_name}</span>
                    <span className="user-role">{user.E_TYPE}</span>
                </div>
                <button onClick={handleLogout} className="btn-logout">
                    Logout
                </button>
            </div>
        </nav>
    );
};

export default Navbar;
