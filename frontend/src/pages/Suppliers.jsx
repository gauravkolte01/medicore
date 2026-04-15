import { useState, useEffect } from 'react';
import { suppliersAPI } from '../services/api';
import './Medicines.css';

const Suppliers = () => {
    const [suppliers, setSuppliers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [showModal, setShowModal] = useState(false);
    const [editingSupplier, setEditingSupplier] = useState(null);
    const [formData, setFormData] = useState({
        SUP_ID: '',
        SUP_NAME: '',
        SUP_ADD: '',
        SUP_PHNO: '',
        SUP_MAIL: ''
    });
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    useEffect(() => {
        loadSuppliers();
    }, [search]);

    const loadSuppliers = async () => {
        try {
            const params = search ? { search } : {};
            const response = await suppliersAPI.getAll(params);
            setSuppliers(response.data.suppliers);
        } catch (error) {
            console.error('Error loading suppliers:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');

        try {
            if (editingSupplier) {
                await suppliersAPI.update(editingSupplier.SUP_ID, {
                    SUP_NAME: formData.SUP_NAME,
                    SUP_ADD: formData.SUP_ADD,
                    SUP_PHNO: formData.SUP_PHNO,
                    SUP_MAIL: formData.SUP_MAIL
                });
                setSuccess('Supplier updated successfully!');
            } else {
                await suppliersAPI.create(formData);
                setSuccess('Supplier created successfully!');
            }

            setShowModal(false);
            loadSuppliers();
            resetForm();
        } catch (error) {
            setError(error.response?.data?.detail || 'Operation failed');
        }
    };

    const handleEdit = (supplier) => {
        setEditingSupplier(supplier);
        setFormData({
            SUP_ID: supplier.SUP_ID,
            SUP_NAME: supplier.SUP_NAME,
            SUP_ADD: supplier.SUP_ADD,
            SUP_PHNO: supplier.SUP_PHNO,
            SUP_MAIL: supplier.SUP_MAIL
        });
        setShowModal(true);
    };

    const handleDelete = async (id) => {
        if (window.confirm('Are you sure you want to delete this supplier?')) {
            try {
                await suppliersAPI.delete(id);
                setSuccess('Supplier deleted!');
                loadSuppliers();
            } catch (error) {
                setError(error.response?.data?.detail || 'Delete failed');
            }
        }
    };

    const resetForm = () => {
        setFormData({
            SUP_ID: '',
            SUP_NAME: '',
            SUP_ADD: '',
            SUP_PHNO: '',
            SUP_MAIL: ''
        });
        setEditingSupplier(null);
        setError('');
    };

    if (loading) {
        return <div className="loading-container"><div className="spinner"></div></div>;
    }

    return (
        <div className="page-container">
            <div className="page-header">
                <h1>📦 Suppliers</h1>
                <button className="btn-primary" onClick={() => { resetForm(); setShowModal(true); }}>
                    <span>+</span> Add Supplier
                </button>
            </div>

            {success && <div className="alert alert-success">{success}</div>}
            {error && <div className="alert alert-error">{error}</div>}

            <div className="filters">
                <input
                    type="text"
                    placeholder="Search suppliers..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    className="search-input"
                />
            </div>

            <div className="table-container">
                <table className="data-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Address</th>
                            <th>Phone</th>
                            <th>Email</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {suppliers.map(s => (
                            <tr key={s.SUP_ID}>
                                <td>{s.SUP_ID}</td>
                                <td>{s.SUP_NAME}</td>
                                <td>{s.SUP_ADD}</td>
                                <td>{s.SUP_PHNO}</td>
                                <td>{s.SUP_MAIL}</td>
                                <td className="actions">
                                    <button className="btn-edit" onClick={() => handleEdit(s)}>Edit</button>
                                    <button className="btn-delete" onClick={() => handleDelete(s.SUP_ID)}>Delete</button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
                {suppliers.length === 0 && <div className="no-data">No suppliers found</div>}
            </div>

            {showModal && (
                <div className="modal-overlay" onClick={() => setShowModal(false)}>
                    <div className="modal" onClick={e => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>{editingSupplier ? 'Edit Supplier' : 'Add Supplier'}</h2>
                            <button className="modal-close" onClick={() => setShowModal(false)}>×</button>
                        </div>
                        <form onSubmit={handleSubmit}>
                            {error && <div className="alert alert-error">{error}</div>}

                            {!editingSupplier && (
                                <div className="form-group">
                                    <label>Supplier ID</label>
                                    <input
                                        type="text"
                                        value={formData.SUP_ID}
                                        onChange={(e) => setFormData({ ...formData, SUP_ID: e.target.value })}
                                        required
                                    />
                                </div>
                            )}

                            <div className="form-group">
                                <label>Supplier Name</label>
                                <input
                                    type="text"
                                    value={formData.SUP_NAME}
                                    onChange={(e) => setFormData({ ...formData, SUP_NAME: e.target.value })}
                                    required
                                />
                            </div>

                            <div className="form-group">
                                <label>Address</label>
                                <input
                                    type="text"
                                    value={formData.SUP_ADD}
                                    onChange={(e) => setFormData({ ...formData, SUP_ADD: e.target.value })}
                                    required
                                />
                            </div>

                            <div className="form-group">
                                <label>Phone</label>
                                <input
                                    type="text"
                                    value={formData.SUP_PHNO}
                                    onChange={(e) => setFormData({ ...formData, SUP_PHNO: e.target.value })}
                                    required
                                />
                            </div>

                            <div className="form-group">
                                <label>Email</label>
                                <input
                                    type="email"
                                    value={formData.SUP_MAIL}
                                    onChange={(e) => setFormData({ ...formData, SUP_MAIL: e.target.value })}
                                    required
                                />
                            </div>

                            <div className="modal-actions">
                                <button type="button" className="btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
                                <button type="submit" className="btn-primary">{editingSupplier ? 'Update' : 'Create'}</button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Suppliers;
