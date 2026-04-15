import { useState, useEffect, useRef } from 'react';
import { purchasesAPI, medicinesAPI, suppliersAPI } from '../services/api';
import './Medicines.css';

const Purchases = () => {
    const [purchases, setPurchases] = useState([]);
    const [medicines, setMedicines] = useState([]);
    const [suppliers, setSuppliers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [formData, setFormData] = useState({
        P_ID: '',
        MED_ID: '',
        SUP_ID: '',
        P_QTY: '',
        P_COST: '',
        PUR_DATE: new Date().toISOString().split('T')[0],
        MFG_DATE: '',
        EXP_DATE: ''
    });
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    // Medicine search states
    const [medicineSearch, setMedicineSearch] = useState('');
    const [filteredMedicines, setFilteredMedicines] = useState([]);
    const [selectedMedicine, setSelectedMedicine] = useState(null);
    const [showMedicineDropdown, setShowMedicineDropdown] = useState(false);

    // Supplier search states
    const [supplierSearch, setSupplierSearch] = useState('');
    const [filteredSuppliers, setFilteredSuppliers] = useState([]);
    const [selectedSupplier, setSelectedSupplier] = useState(null);
    const [showSupplierDropdown, setShowSupplierDropdown] = useState(false);

    const medicineSearchRef = useRef(null);
    const supplierSearchRef = useRef(null);

    useEffect(() => {
        loadData();
    }, []);

    // Close dropdowns when clicking outside
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (medicineSearchRef.current && !medicineSearchRef.current.contains(event.target)) {
                setShowMedicineDropdown(false);
            }
            if (supplierSearchRef.current && !supplierSearchRef.current.contains(event.target)) {
                setShowSupplierDropdown(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const loadData = async () => {
        try {
            const [purchasesRes, medsRes, suppliersRes] = await Promise.all([
                purchasesAPI.getAll(),
                medicinesAPI.getAll(),
                suppliersAPI.getAll()
            ]);
            setPurchases(purchasesRes.data.purchases);
            setMedicines(medsRes.data.medicines);
            setSuppliers(suppliersRes.data.suppliers);
        } catch (error) {
            console.error('Error loading data:', error);
        } finally {
            setLoading(false);
        }
    };

    // Medicine search handler
    const handleMedicineSearch = (value) => {
        setMedicineSearch(value);
        setSelectedMedicine(null);
        setFormData({ ...formData, MED_ID: '' });

        if (value.length >= 1) {
            const filtered = medicines.filter(m =>
                m.MED_NAME.toLowerCase().includes(value.toLowerCase()) ||
                m.MED_ID.toString().includes(value)
            );
            setFilteredMedicines(filtered);
            setShowMedicineDropdown(true);
        } else {
            setFilteredMedicines([]);
            setShowMedicineDropdown(false);
        }
    };

    const selectMedicine = (medicine) => {
        setSelectedMedicine(medicine);
        setMedicineSearch(medicine.MED_NAME);
        setFormData({ ...formData, MED_ID: medicine.MED_ID });
        setShowMedicineDropdown(false);
    };

    // Supplier search handler
    const handleSupplierSearch = (value) => {
        setSupplierSearch(value);
        setSelectedSupplier(null);
        setFormData({ ...formData, SUP_ID: '' });

        if (value.length >= 1) {
            const filtered = suppliers.filter(s =>
                s.SUP_NAME.toLowerCase().includes(value.toLowerCase()) ||
                s.SUP_ID.toString().includes(value)
            );
            setFilteredSuppliers(filtered);
            setShowSupplierDropdown(true);
        } else {
            setFilteredSuppliers([]);
            setShowSupplierDropdown(false);
        }
    };

    const selectSupplier = (supplier) => {
        setSelectedSupplier(supplier);
        setSupplierSearch(supplier.SUP_NAME);
        setFormData({ ...formData, SUP_ID: supplier.SUP_ID });
        setShowSupplierDropdown(false);
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');

        if (!formData.MED_ID || !formData.SUP_ID) {
            setError('Please select a medicine and supplier');
            return;
        }

        try {
            await purchasesAPI.create({
                ...formData,
                P_QTY: parseInt(formData.P_QTY),
                P_COST: parseFloat(formData.P_COST)
            });
            setSuccess('Purchase recorded successfully!');
            setShowModal(false);
            loadData();
            resetForm();
        } catch (error) {
            setError(error.response?.data?.detail || 'Operation failed');
        }
    };

    const handleDelete = async (purchaseId, medicineId) => {
        if (window.confirm('Are you sure you want to delete this purchase?')) {
            try {
                await purchasesAPI.delete(purchaseId, medicineId);
                setSuccess('Purchase deleted!');
                loadData();
            } catch (error) {
                setError(error.response?.data?.detail || 'Delete failed');
            }
        }
    };

    const resetForm = () => {
        setFormData({
            P_ID: '',
            MED_ID: '',
            SUP_ID: '',
            P_QTY: '',
            P_COST: '',
            PUR_DATE: new Date().toISOString().split('T')[0],
            MFG_DATE: '',
            EXP_DATE: ''
        });
        setMedicineSearch('');
        setSelectedMedicine(null);
        setSupplierSearch('');
        setSelectedSupplier(null);
        setError('');
    };

    const getExpiryStatus = (purchase) => {
        if (purchase.is_expired) return { class: 'expired', text: 'Expired' };
        if (purchase.is_expiring_soon) return { class: 'warning', text: `${purchase.days_until_expiry} days` };
        return { class: 'ok', text: 'OK' };
    };

    if (loading) {
        return <div className="loading-container"><div className="spinner"></div></div>;
    }

    return (
        <div className="page-container">
            <div className="page-header">
                <h1>📋 Purchases / Inventory</h1>
                <button className="btn-primary" onClick={() => { resetForm(); setShowModal(true); }}>
                    <span>+</span> Add Purchase
                </button>
            </div>

            {success && <div className="alert alert-success">{success}</div>}
            {error && <div className="alert alert-error">{error}</div>}

            <div className="table-container">
                <table className="data-table">
                    <thead>
                        <tr>
                            <th>P_ID</th>
                            <th>Medicine</th>
                            <th>Supplier</th>
                            <th>Qty</th>
                            <th>Cost (₹)</th>
                            <th>Purchase Date</th>
                            <th>Mfg Date</th>
                            <th>Exp Date</th>
                            <th>Status</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {purchases.map(p => {
                            const status = getExpiryStatus(p);
                            return (
                                <tr key={`${p.P_ID}-${p.MED_ID}`}>
                                    <td>{p.P_ID}</td>
                                    <td>{p.medicine_name}</td>
                                    <td>{p.supplier_name}</td>
                                    <td>{p.P_QTY}</td>
                                    <td>₹{parseFloat(p.P_COST).toFixed(2)}</td>
                                    <td>{new Date(p.PUR_DATE).toLocaleDateString()}</td>
                                    <td>{new Date(p.MFG_DATE).toLocaleDateString()}</td>
                                    <td>{new Date(p.EXP_DATE).toLocaleDateString()}</td>
                                    <td className={status.class}>{status.text}</td>
                                    <td className="actions">
                                        <button className="btn-delete" onClick={() => handleDelete(p.P_ID, p.MED_ID)}>Delete</button>
                                    </td>
                                </tr>
                            );
                        })}
                    </tbody>
                </table>
                {purchases.length === 0 && <div className="no-data">No purchases found</div>}
            </div>

            {showModal && (
                <div className="modal-overlay" onClick={() => setShowModal(false)}>
                    <div className="modal" onClick={e => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>Add Purchase</h2>
                            <button className="modal-close" onClick={() => setShowModal(false)}>×</button>
                        </div>
                        <form onSubmit={handleSubmit}>
                            {error && <div className="alert alert-error">{error}</div>}

                            <div className="form-group">
                                <label>Purchase ID</label>
                                <input
                                    type="text"
                                    value={formData.P_ID}
                                    onChange={(e) => setFormData({ ...formData, P_ID: e.target.value })}
                                    required
                                />
                            </div>

                            <div className="form-row">
                                <div className="form-group">
                                    <label>Medicine</label>
                                    <div className="inline-search-wrapper" ref={medicineSearchRef}>
                                        <input
                                            type="text"
                                            value={medicineSearch}
                                            onChange={(e) => handleMedicineSearch(e.target.value)}
                                            onFocus={() => medicineSearch.length >= 1 && setShowMedicineDropdown(true)}
                                            placeholder="Search medicine..."
                                            className="inline-search-input"
                                        />
                                        {selectedMedicine && <span className="selected-badge">✓</span>}
                                        {showMedicineDropdown && (
                                            <div className="inline-search-dropdown">
                                                {filteredMedicines.length > 0 ? (
                                                    filteredMedicines.slice(0, 8).map(m => (
                                                        <div
                                                            key={m.MED_ID}
                                                            className="inline-search-item"
                                                            onClick={() => selectMedicine(m)}
                                                        >
                                                            <span className="item-name">{m.MED_NAME}</span>
                                                            <span className="item-info">ID: {m.MED_ID}</span>
                                                        </div>
                                                    ))
                                                ) : (
                                                    <div className="no-results">No medicines found</div>
                                                )}
                                            </div>
                                        )}
                                    </div>
                                </div>
                                <div className="form-group">
                                    <label>Supplier</label>
                                    <div className="inline-search-wrapper" ref={supplierSearchRef}>
                                        <input
                                            type="text"
                                            value={supplierSearch}
                                            onChange={(e) => handleSupplierSearch(e.target.value)}
                                            onFocus={() => supplierSearch.length >= 1 && setShowSupplierDropdown(true)}
                                            placeholder="Search supplier..."
                                            className="inline-search-input"
                                        />
                                        {selectedSupplier && <span className="selected-badge">✓</span>}
                                        {showSupplierDropdown && (
                                            <div className="inline-search-dropdown">
                                                {filteredSuppliers.length > 0 ? (
                                                    filteredSuppliers.slice(0, 8).map(s => (
                                                        <div
                                                            key={s.SUP_ID}
                                                            className="inline-search-item"
                                                            onClick={() => selectSupplier(s)}
                                                        >
                                                            <span className="item-name">{s.SUP_NAME}</span>
                                                            <span className="item-info">ID: {s.SUP_ID}</span>
                                                        </div>
                                                    ))
                                                ) : (
                                                    <div className="no-results">No suppliers found</div>
                                                )}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            </div>

                            <div className="form-row">
                                <div className="form-group">
                                    <label>Quantity</label>
                                    <input
                                        type="number"
                                        value={formData.P_QTY}
                                        onChange={(e) => setFormData({ ...formData, P_QTY: e.target.value })}
                                        required
                                    />
                                </div>
                                <div className="form-group">
                                    <label>Cost (₹)</label>
                                    <input
                                        type="number"
                                        step="0.01"
                                        value={formData.P_COST}
                                        onChange={(e) => setFormData({ ...formData, P_COST: e.target.value })}
                                        required
                                    />
                                </div>
                            </div>

                            <div className="form-group">
                                <label>Purchase Date</label>
                                <input
                                    type="date"
                                    value={formData.PUR_DATE}
                                    onChange={(e) => setFormData({ ...formData, PUR_DATE: e.target.value })}
                                    required
                                />
                            </div>

                            <div className="form-row">
                                <div className="form-group">
                                    <label>Manufacturing Date</label>
                                    <input
                                        type="date"
                                        value={formData.MFG_DATE}
                                        onChange={(e) => setFormData({ ...formData, MFG_DATE: e.target.value })}
                                        required
                                    />
                                </div>
                                <div className="form-group">
                                    <label>Expiry Date</label>
                                    <input
                                        type="date"
                                        value={formData.EXP_DATE}
                                        onChange={(e) => setFormData({ ...formData, EXP_DATE: e.target.value })}
                                        required
                                    />
                                </div>
                            </div>

                            <div className="modal-actions">
                                <button type="button" className="btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
                                <button type="submit" className="btn-primary">Create</button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Purchases;
