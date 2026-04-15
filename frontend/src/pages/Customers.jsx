import { useState, useEffect } from 'react';
import { customersAPI } from '../services/api';
import './Medicines.css';

const Customers = () => {
    const [customers, setCustomers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [search, setSearch] = useState('');
    const [showModal, setShowModal] = useState(false);
    const [editingCustomer, setEditingCustomer] = useState(null);
    const [formData, setFormData] = useState({
        C_ID: '',
        C_FNAME: '',
        C_LNAME: '',
        C_AGE: '',
        C_SEX: 'Male',
        C_PHNO: '',
        C_MAIL: ''
    });
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    useEffect(() => {
        loadCustomers();
    }, [search]);

    const loadCustomers = async () => {
        try {
            const params = search ? { search } : {};
            const response = await customersAPI.getAll(params);
            setCustomers(response.data.customers);
        } catch (error) {
            console.error('Error loading customers:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');

        try {
            if (editingCustomer) {
                await customersAPI.update(editingCustomer.C_ID, {
                    C_FNAME: formData.C_FNAME,
                    C_LNAME: formData.C_LNAME,
                    C_AGE: parseInt(formData.C_AGE),
                    C_SEX: formData.C_SEX,
                    C_PHNO: formData.C_PHNO,
                    C_MAIL: formData.C_MAIL
                });
                setSuccess('Customer updated successfully!');
            } else {
                await customersAPI.create({
                    ...formData,
                    C_AGE: parseInt(formData.C_AGE)
                });
                setSuccess('Customer created successfully!');
            }

            setShowModal(false);
            loadCustomers();
            resetForm();
        } catch (error) {
            setError(error.response?.data?.detail || 'Operation failed');
        }
    };

    const handleEdit = (customer) => {
        setEditingCustomer(customer);
        setFormData({
            C_ID: customer.C_ID,
            C_FNAME: customer.C_FNAME,
            C_LNAME: customer.C_LNAME || '',
            C_AGE: customer.C_AGE,
            C_SEX: customer.C_SEX,
            C_PHNO: customer.C_PHNO,
            C_MAIL: customer.C_MAIL || ''
        });
        setShowModal(true);
    };

    const handleDelete = async (id) => {
        if (window.confirm('Are you sure?')) {
            try {
                await customersAPI.delete(id);
                setSuccess('Customer deleted!');
                loadCustomers();
            } catch (error) {
                setError(error.response?.data?.detail || 'Delete failed');
            }
        }
    };

    const resetForm = () => {
        setFormData({
            C_ID: '',
            C_FNAME: '',
            C_LNAME: '',
            C_AGE: '',
            C_SEX: 'Male',
            C_PHNO: '',
            C_MAIL: ''
        });
        setEditingCustomer(null);
        setError('');
    };

    if (loading) {
        return <div className="loading-container"><div className="spinner"></div></div>;
    }

    return (
        <div className="page-container">
            <div className="page-header">
                <h1>👥 Customers</h1>
                <button className="btn-primary" onClick={() => { resetForm(); setShowModal(true); }}>
                    <span>+</span> Add Customer
                </button>
            </div>

            {success && <div className="alert alert-success">{success}</div>}
            {error && <div className="alert alert-error">{error}</div>}

            <div className="filters">
                <input
                    type="text"
                    placeholder="Search customers..."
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
                            <th>Age</th>
                            <th>Gender</th>
                            <th>Phone</th>
                            <th>Email</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {customers.map(c => (
                            <tr key={c.C_ID}>
                                <td>{c.C_ID}</td>
                                <td>{c.full_name}</td>
                                <td>{c.C_AGE}</td>
                                <td>{c.C_SEX}</td>
                                <td>{c.C_PHNO}</td>
                                <td>{c.C_MAIL || '-'}</td>
                                <td className="actions">
                                    <button className="btn-edit" onClick={() => handleEdit(c)}>Edit</button>
                                    <button className="btn-delete" onClick={() => handleDelete(c.C_ID)}>Delete</button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
                {customers.length === 0 && <div className="no-data">No customers found</div>}
            </div>

            {showModal && (
                <div className="modal-overlay" onClick={() => setShowModal(false)}>
                    <div className="modal" onClick={e => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>{editingCustomer ? 'Edit Customer' : 'Add Customer'}</h2>
                            <button className="modal-close" onClick={() => setShowModal(false)}>×</button>
                        </div>
                        <form onSubmit={handleSubmit}>
                            {error && <div className="alert alert-error">{error}</div>}

                            {!editingCustomer && (
                                <div className="form-group">
                                    <label>Customer ID</label>
                                    <input type="text" value={formData.C_ID} onChange={(e) => setFormData({ ...formData, C_ID: e.target.value })} required />
                                </div>
                            )}

                            <div className="form-row">
                                <div className="form-group">
                                    <label>First Name</label>
                                    <input type="text" value={formData.C_FNAME} onChange={(e) => setFormData({ ...formData, C_FNAME: e.target.value })} required />
                                </div>
                                <div className="form-group">
                                    <label>Last Name</label>
                                    <input type="text" value={formData.C_LNAME} onChange={(e) => setFormData({ ...formData, C_LNAME: e.target.value })} />
                                </div>
                            </div>

                            <div className="form-row">
                                <div className="form-group">
                                    <label>Age</label>
                                    <input type="number" value={formData.C_AGE} onChange={(e) => setFormData({ ...formData, C_AGE: e.target.value })} required />
                                </div>
                                <div className="form-group">
                                    <label>Gender</label>
                                    <select value={formData.C_SEX} onChange={(e) => setFormData({ ...formData, C_SEX: e.target.value })}>
                                        <option value="Male">Male</option>
                                        <option value="Female">Female</option>
                                    </select>
                                </div>
                            </div>

                            <div className="form-group">
                                <label>Phone</label>
                                <input type="text" value={formData.C_PHNO} onChange={(e) => setFormData({ ...formData, C_PHNO: e.target.value })} required />
                            </div>

                            <div className="form-group">
                                <label>Email</label>
                                <input type="email" value={formData.C_MAIL} onChange={(e) => setFormData({ ...formData, C_MAIL: e.target.value })} />
                            </div>

                            <div className="modal-actions">
                                <button type="button" className="btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
                                <button type="submit" className="btn-primary">{editingCustomer ? 'Update' : 'Create'}</button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Customers;
