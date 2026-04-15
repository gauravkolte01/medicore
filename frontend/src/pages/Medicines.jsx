import { useState, useEffect, useRef } from 'react';
import { medicinesAPI } from '../services/api';
import './Medicines.css';

const Medicines = () => {
    const [medicines, setMedicines] = useState([]);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [category, setCategory] = useState('');
    const [categories, setCategories] = useState([]);
    const [showModal, setShowModal] = useState(false);
    const [editingMedicine, setEditingMedicine] = useState(null);
    const [formData, setFormData] = useState({
        MED_ID: '',
        MED_NAME: '',
        CATEGORY: '',
        MED_PRICE: '',
        MED_QTY: 0,
        LOCATION_RACK: ''
    });
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    // Category search states
    const [categorySearch, setCategorySearch] = useState('');
    const [filteredCategories, setFilteredCategories] = useState([]);
    const [showCategoryDropdown, setShowCategoryDropdown] = useState(false);
    const categorySearchRef = useRef(null);

    useEffect(() => {
        loadMedicines();
        loadCategories();
    }, [search, category]);

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (categorySearchRef.current && !categorySearchRef.current.contains(event.target)) {
                setShowCategoryDropdown(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const loadMedicines = async () => {
        try {
            const params = {};
            if (search) params.search = search;
            if (category) params.category = category;

            const response = await medicinesAPI.getAll(params);
            setMedicines(response.data.medicines);
        } catch (error) {
            console.error('Error loading medicines:', error);
        } finally {
            setLoading(false);
        }
    };

    const loadCategories = async () => {
        try {
            const response = await medicinesAPI.getCategories();
            setCategories(response.data);
        } catch (error) {
            console.error('Error loading categories:', error);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setSuccess('');

        try {
            if (editingMedicine) {
                await medicinesAPI.update(editingMedicine.MED_ID, {
                    MED_NAME: formData.MED_NAME,
                    CATEGORY: formData.CATEGORY,
                    MED_PRICE: parseFloat(formData.MED_PRICE),
                    MED_QTY: parseInt(formData.MED_QTY),
                    LOCATION_RACK: formData.LOCATION_RACK
                });
                setSuccess('Medicine updated successfully!');
            } else {
                await medicinesAPI.create({
                    ...formData,
                    MED_PRICE: parseFloat(formData.MED_PRICE),
                    MED_QTY: parseInt(formData.MED_QTY)
                });
                setSuccess('Medicine created successfully!');
            }

            setShowModal(false);
            loadMedicines();
            loadCategories();
            resetForm();
        } catch (error) {
            setError(error.response?.data?.detail || 'Operation failed');
        }
    };

    const handleEdit = (medicine) => {
        setEditingMedicine(medicine);
        setFormData({
            MED_ID: medicine.MED_ID,
            MED_NAME: medicine.MED_NAME,
            CATEGORY: medicine.CATEGORY || '',
            MED_PRICE: medicine.MED_PRICE,
            MED_QTY: medicine.MED_QTY,
            LOCATION_RACK: medicine.LOCATION_RACK || ''
        });
        setShowModal(true);
    };

    const handleDelete = async (id) => {
        if (window.confirm('Are you sure you want to delete this medicine?')) {
            try {
                await medicinesAPI.delete(id);
                setSuccess('Medicine deleted successfully!');
                loadMedicines();
            } catch (error) {
                setError(error.response?.data?.detail || 'Delete failed');
            }
        }
    };

    const resetForm = () => {
        setFormData({
            MED_ID: '',
            MED_NAME: '',
            CATEGORY: '',
            MED_PRICE: '',
            MED_QTY: 0,
            LOCATION_RACK: ''
        });
        setEditingMedicine(null);
        setError('');
    };

    const openCreateModal = () => {
        resetForm();
        setShowModal(true);
    };

    const formatExpiryDate = (dateStr) => {
        if (!dateStr) return '-';
        return new Date(dateStr).toLocaleDateString();
    };

    const getExpiryBadgeClass = (status) => {
        switch (status) {
            case 'expired':
                return 'badge-expired';
            case 'expiring_soon':
                return 'badge-expiring';
            case 'ok':
                return 'badge-ok';
            default:
                return 'badge-none';
        }
    };

    const getExpiryLabel = (med) => {
        if (!med.expiry_status) return 'No data';
        if (med.expiry_status === 'expired') return 'Expired';
        if (med.expiry_status === 'expiring_soon') return `${med.days_until_expiry}d`;
        return 'OK';
    };

    if (loading) {
        return (
            <div className="loading-container">
                <div className="spinner"></div>
                <p>Loading medicines...</p>
            </div>
        );
    }

    return (
        <div className="page-container">
            <div className="page-header">
                <h1>💊 Medicine Management</h1>
                <button className="btn-primary" onClick={openCreateModal}>
                    <span>+</span> Add Medicine
                </button>
            </div>

            {success && <div className="alert alert-success">{success}</div>}
            {error && <div className="alert alert-error">{error}</div>}

            <div className="filters">
                <input
                    type="text"
                    placeholder="Search medicines..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    className="search-input"
                />
                <div className="category-search-wrapper" ref={categorySearchRef}>
                    <input
                        type="text"
                        placeholder="Filter by category..."
                        value={categorySearch}
                        onChange={(e) => {
                            const value = e.target.value;
                            setCategorySearch(value);
                            if (value === '') {
                                setCategory('');
                                setFilteredCategories([]);
                                setShowCategoryDropdown(false);
                            } else {
                                const filtered = categories.filter(cat =>
                                    cat.toLowerCase().includes(value.toLowerCase())
                                );
                                setFilteredCategories(filtered);
                                setShowCategoryDropdown(true);
                            }
                        }}
                        onFocus={() => {
                            if (categories.length > 0) {
                                setFilteredCategories(categories);
                                setShowCategoryDropdown(true);
                            }
                        }}
                        className="category-search-input"
                    />
                    {category && (
                        <button
                            className="clear-category-btn"
                            onClick={() => {
                                setCategory('');
                                setCategorySearch('');
                                setShowCategoryDropdown(false);
                            }}
                        >
                            ×
                        </button>
                    )}
                    {showCategoryDropdown && (
                        <div className="category-dropdown">
                            <div
                                className="category-item"
                                onClick={() => {
                                    setCategory('');
                                    setCategorySearch('');
                                    setShowCategoryDropdown(false);
                                }}
                            >
                                All Categories
                            </div>
                            {filteredCategories.map(cat => (
                                <div
                                    key={cat}
                                    className="category-item"
                                    onClick={() => {
                                        setCategory(cat);
                                        setCategorySearch(cat);
                                        setShowCategoryDropdown(false);
                                    }}
                                >
                                    {cat}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>

            <div className="table-container">
                <table className="data-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Category</th>
                            <th>Price (₹)</th>
                            <th>Stock</th>
                            <th>Expiry</th>
                            <th>Location</th>
                            <th>Status</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {medicines.map(med => (
                            <tr key={med.MED_ID}>
                                <td>{med.MED_ID}</td>
                                <td>{med.MED_NAME}</td>
                                <td>{med.CATEGORY}</td>
                                <td>₹{parseFloat(med.MED_PRICE).toFixed(2)}</td>
                                <td>{med.MED_QTY}</td>
                                <td>
                                    <div className="expiry-cell">
                                        <span className={`expiry-badge ${getExpiryBadgeClass(med.expiry_status)}`}>
                                            {getExpiryLabel(med)}
                                        </span>
                                        {med.nearest_expiry && (
                                            <span className="expiry-date">{formatExpiryDate(med.nearest_expiry)}</span>
                                        )}
                                    </div>
                                </td>
                                <td>{med.LOCATION_RACK}</td>
                                <td>
                                    <span className={`badge ${med.is_low_stock ? 'badge-warning' : 'badge-success'}`}>
                                        {med.is_low_stock ? 'Low Stock' : 'In Stock'}
                                    </span>
                                </td>
                                <td className="actions">
                                    <button className="btn-edit" onClick={() => handleEdit(med)}>Edit</button>
                                    <button className="btn-delete" onClick={() => handleDelete(med.MED_ID)}>Delete</button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>

                {medicines.length === 0 && (
                    <div className="no-data">No medicines found</div>
                )}
            </div>

            {showModal && (
                <div className="modal-overlay" onClick={() => setShowModal(false)}>
                    <div className="modal" onClick={e => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>{editingMedicine ? 'Edit Medicine' : 'Add New Medicine'}</h2>
                            <button className="modal-close" onClick={() => setShowModal(false)}>×</button>
                        </div>
                        <form onSubmit={handleSubmit}>
                            {error && <div className="alert alert-error">{error}</div>}

                            {!editingMedicine && (
                                <div className="form-group">
                                    <label>Medicine ID</label>
                                    <input
                                        type="text"
                                        value={formData.MED_ID}
                                        onChange={(e) => setFormData({ ...formData, MED_ID: e.target.value })}
                                        required
                                        placeholder="e.g., 123012"
                                    />
                                </div>
                            )}

                            <div className="form-group">
                                <label>Medicine Name</label>
                                <input
                                    type="text"
                                    value={formData.MED_NAME}
                                    onChange={(e) => setFormData({ ...formData, MED_NAME: e.target.value })}
                                    required
                                    placeholder="Medicine name"
                                />
                            </div>

                            <div className="form-row">
                                <div className="form-group">
                                    <label>Category</label>
                                    <input
                                        type="text"
                                        value={formData.CATEGORY}
                                        onChange={(e) => setFormData({ ...formData, CATEGORY: e.target.value })}
                                        placeholder="Tablet, Syrup, etc."
                                    />
                                </div>
                                <div className="form-group">
                                    <label>Price (₹)</label>
                                    <input
                                        type="number"
                                        step="0.01"
                                        value={formData.MED_PRICE}
                                        onChange={(e) => setFormData({ ...formData, MED_PRICE: e.target.value })}
                                        required
                                        placeholder="0.00"
                                    />
                                </div>
                            </div>

                            <div className="form-row">
                                <div className="form-group">
                                    <label>Quantity</label>
                                    <input
                                        type="number"
                                        value={formData.MED_QTY}
                                        onChange={(e) => setFormData({ ...formData, MED_QTY: e.target.value })}
                                        placeholder="0"
                                    />
                                </div>
                                <div className="form-group">
                                    <label>Location/Rack</label>
                                    <input
                                        type="text"
                                        value={formData.LOCATION_RACK}
                                        onChange={(e) => setFormData({ ...formData, LOCATION_RACK: e.target.value })}
                                        placeholder="e.g., rack 5"
                                    />
                                </div>
                            </div>

                            {/* Expiry Info (read-only when editing) */}
                            {editingMedicine && (
                                <div className="expiry-info-section">
                                    <label>📅 Expiry Information</label>
                                    <div className="expiry-info-box">
                                        {editingMedicine.nearest_expiry ? (
                                            <>
                                                <div className="expiry-info-row">
                                                    <span>Nearest Expiry:</span>
                                                    <strong>{formatExpiryDate(editingMedicine.nearest_expiry)}</strong>
                                                </div>
                                                <div className="expiry-info-row">
                                                    <span>Status:</span>
                                                    <span className={`expiry-badge ${getExpiryBadgeClass(editingMedicine.expiry_status)}`}>
                                                        {editingMedicine.expiry_status === 'expired' && '🔴 Expired'}
                                                        {editingMedicine.expiry_status === 'expiring_soon' && `🟡 Expiring in ${editingMedicine.days_until_expiry} days`}
                                                        {editingMedicine.expiry_status === 'ok' && '🟢 OK'}
                                                    </span>
                                                </div>
                                                <p className="expiry-note">
                                                    ℹ️ Expiry dates are tracked per purchase batch. Manage via Purchases.
                                                </p>
                                            </>
                                        ) : (
                                            <p className="no-expiry">No purchase/expiry data available for this medicine.</p>
                                        )}
                                    </div>
                                </div>
                            )}

                            <div className="modal-actions">
                                <button type="button" className="btn-secondary" onClick={() => setShowModal(false)}>
                                    Cancel
                                </button>
                                <button type="submit" className="btn-primary">
                                    {editingMedicine ? 'Update' : 'Create'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Medicines;
