import { useState, useEffect } from 'react';
import { usersAPI } from '../services/api';
import './Medicines.css';

const Users = () => {
    const [users, setUsers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [editingUser, setEditingUser] = useState(null);
    const [formData, setFormData] = useState({
        E_ID: '',
        E_FNAME: '',
        E_LNAME: '',
        BDATE: '',
        E_AGE: '',
        E_SEX: 'Male',
        E_TYPE: 'Pharmacist',
        E_JDATE: new Date().toISOString().split('T')[0],
        E_SAL: '',
        E_PHNO: '',
        E_MAIL: '',
        E_ADD: '',
        username: '',
        password: ''
    });
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    // OTP verification state
    const [otpStep, setOtpStep] = useState(1); // 1: Form, 2: OTP verification
    const [otp, setOtp] = useState('');
    const [otpSending, setOtpSending] = useState(false);

    useEffect(() => {
        loadUsers();
    }, []);

    const loadUsers = async () => {
        try {
            const response = await usersAPI.getAll();
            setUsers(response.data.employees);
        } catch (error) {
            console.error('Error loading users:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleSendOtp = async (e) => {
        e.preventDefault();
        setError('');
        setOtpSending(true);

        // Validate email is provided
        if (!formData.E_MAIL) {
            setError('Email is required for verification');
            setOtpSending(false);
            return;
        }

        try {
            const dataToSend = {
                ...formData,
                E_AGE: parseInt(formData.E_AGE),
                E_SAL: parseFloat(formData.E_SAL)
            };

            await usersAPI.sendOtp(dataToSend);
            setSuccess(`OTP sent to ${formData.E_MAIL}. Please enter the code to verify.`);
            setOtpStep(2);
        } catch (error) {
            setError(error.response?.data?.detail || 'Failed to send OTP');
        } finally {
            setOtpSending(false);
        }
    };

    const handleVerifyAndCreate = async (e) => {
        e.preventDefault();
        setError('');

        if (!otp || otp.length !== 6) {
            setError('Please enter a valid 6-digit OTP');
            return;
        }

        try {
            const dataToSend = {
                ...formData,
                E_AGE: parseInt(formData.E_AGE),
                E_SAL: parseFloat(formData.E_SAL)
            };

            await usersAPI.create(dataToSend, otp);
            setSuccess('User created successfully!');
            setShowModal(false);
            loadUsers();
            resetForm();
        } catch (error) {
            setError(error.response?.data?.detail || 'Failed to create user');
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');

        if (editingUser) {
            // Update existing user (no OTP needed)
            try {
                await usersAPI.update(editingUser.E_ID, {
                    E_FNAME: formData.E_FNAME,
                    E_LNAME: formData.E_LNAME,
                    E_AGE: parseInt(formData.E_AGE),
                    E_SEX: formData.E_SEX,
                    E_SAL: parseFloat(formData.E_SAL),
                    E_PHNO: formData.E_PHNO,
                    E_MAIL: formData.E_MAIL,
                    E_ADD: formData.E_ADD
                });
                setSuccess('User updated successfully!');
                setShowModal(false);
                loadUsers();
                resetForm();
            } catch (error) {
                setError(error.response?.data?.detail || 'Update failed');
            }
        } else {
            // New user - send OTP first
            await handleSendOtp(e);
        }
    };

    const handleResendOtp = async () => {
        setError('');
        setOtpSending(true);
        try {
            const dataToSend = {
                ...formData,
                E_AGE: parseInt(formData.E_AGE),
                E_SAL: parseFloat(formData.E_SAL)
            };
            await usersAPI.sendOtp(dataToSend);
            setSuccess('New OTP sent to ' + formData.E_MAIL);
        } catch (error) {
            setError(error.response?.data?.detail || 'Failed to resend OTP');
        } finally {
            setOtpSending(false);
        }
    };

    const handleEdit = (user) => {
        setEditingUser(user);
        setFormData({
            ...user,
            BDATE: user.BDATE || '',
            E_JDATE: user.E_JDATE || '',
            E_LNAME: user.E_LNAME || '',
            E_MAIL: user.E_MAIL || '',
            E_ADD: user.E_ADD || ''
        });
        setOtpStep(1);
        setOtp('');
        setShowModal(true);
    };

    const handleDelete = async (id) => {
        if (window.confirm('Are you sure you want to delete this user? This action cannot be undone.')) {
            try {
                await usersAPI.delete(id);
                setSuccess('User deleted successfully!');
                loadUsers();
            } catch (error) {
                setError(error.response?.data?.detail || 'Delete failed');
            }
        }
    };

    const handleRevoke = async (id) => {
        if (window.confirm('This will revoke login access but keep the employee record. Continue?')) {
            try {
                await usersAPI.revoke(id);
                setSuccess('User access revoked successfully!');
                loadUsers();
            } catch (error) {
                setError(error.response?.data?.detail || 'Revoke failed');
            }
        }
    };

    const resetForm = () => {
        setFormData({
            E_ID: '',
            E_FNAME: '',
            E_LNAME: '',
            BDATE: '',
            E_AGE: '',
            E_SEX: 'Male',
            E_TYPE: 'Pharmacist',
            E_JDATE: new Date().toISOString().split('T')[0],
            E_SAL: '',
            E_PHNO: '',
            E_MAIL: '',
            E_ADD: '',
            username: '',
            password: ''
        });
        setEditingUser(null);
        setOtpStep(1);
        setOtp('');
        setError('');
        setSuccess('');
    };

    if (loading) {
        return <div className="loading-container"><div className="spinner"></div></div>;
    }

    return (
        <div className="page-container">
            <div className="page-header">
                <h1>👤 User Management</h1>
                <button className="btn-primary" onClick={() => { resetForm(); setShowModal(true); }}>
                    <span>+</span> Add User
                </button>
            </div>

            {success && <div className="alert alert-success">{success}</div>}
            {error && <div className="alert alert-error">{error}</div>}

            <div className="table-container">
                <table className="data-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Type</th>
                            <th>Username</th>
                            <th>Phone</th>
                            <th>Email</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {users.map(u => (
                            <tr key={u.E_ID}>
                                <td>{u.E_ID}</td>
                                <td>{u.full_name}</td>
                                <td>
                                    <span className={`badge ${u.is_admin ? 'badge-error' : 'badge-success'}`}>
                                        {u.E_TYPE}
                                    </span>
                                </td>
                                <td>{u.username || '-'}</td>
                                <td>{u.E_PHNO}</td>
                                <td>{u.E_MAIL || '-'}</td>
                                <td className="actions">
                                    <button className="btn-edit" onClick={() => handleEdit(u)}>Edit</button>
                                    {!u.is_admin && u.username && (
                                        <button className="btn-warning" onClick={() => handleRevoke(u.E_ID)}>Revoke</button>
                                    )}
                                    {!u.is_admin && (
                                        <button className="btn-delete" onClick={() => handleDelete(u.E_ID)}>Delete</button>
                                    )}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {showModal && (
                <div className="modal-overlay" onClick={() => setShowModal(false)}>
                    <div className="modal" onClick={e => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>
                                {editingUser
                                    ? 'Edit User'
                                    : otpStep === 1
                                        ? 'Add New User'
                                        : 'Verify Email OTP'}
                            </h2>
                            <button className="modal-close" onClick={() => setShowModal(false)}>×</button>
                        </div>

                        {/* Step 1: User Form */}
                        {otpStep === 1 && (
                            <form onSubmit={handleSubmit}>
                                {error && <div className="alert alert-error">{error}</div>}

                                {!editingUser && (
                                    <>
                                        <div className="form-group">
                                            <label>Employee ID</label>
                                            <input type="text" value={formData.E_ID} onChange={(e) => setFormData({ ...formData, E_ID: e.target.value })} required />
                                        </div>
                                        <div className="form-row">
                                            <div className="form-group">
                                                <label>Username</label>
                                                <input type="text" value={formData.username} onChange={(e) => setFormData({ ...formData, username: e.target.value })} required />
                                            </div>
                                            <div className="form-group">
                                                <label>Password</label>
                                                <input type="password" value={formData.password} onChange={(e) => setFormData({ ...formData, password: e.target.value })} required />
                                            </div>
                                        </div>
                                    </>
                                )}

                                <div className="form-row">
                                    <div className="form-group">
                                        <label>First Name</label>
                                        <input type="text" value={formData.E_FNAME} onChange={(e) => setFormData({ ...formData, E_FNAME: e.target.value })} required />
                                    </div>
                                    <div className="form-group">
                                        <label>Last Name</label>
                                        <input type="text" value={formData.E_LNAME} onChange={(e) => setFormData({ ...formData, E_LNAME: e.target.value })} />
                                    </div>
                                </div>

                                <div className="form-row">
                                    <div className="form-group">
                                        <label>Birth Date</label>
                                        <input type="date" value={formData.BDATE} onChange={(e) => setFormData({ ...formData, BDATE: e.target.value })} required={!editingUser} />
                                    </div>
                                    <div className="form-group">
                                        <label>Age</label>
                                        <input type="number" value={formData.E_AGE} onChange={(e) => setFormData({ ...formData, E_AGE: e.target.value })} required />
                                    </div>
                                </div>

                                <div className="form-row">
                                    <div className="form-group">
                                        <label>Gender</label>
                                        <select value={formData.E_SEX} onChange={(e) => setFormData({ ...formData, E_SEX: e.target.value })}>
                                            <option value="Male">Male</option>
                                            <option value="Female">Female</option>
                                        </select>
                                    </div>
                                    <div className="form-group">
                                        <label>Type</label>
                                        <select value={formData.E_TYPE} onChange={(e) => setFormData({ ...formData, E_TYPE: e.target.value })} disabled={editingUser}>
                                            <option value="Pharmacist">Pharmacist</option>
                                            <option value="Manager">Manager</option>
                                        </select>
                                    </div>
                                </div>

                                <div className="form-row">
                                    <div className="form-group">
                                        <label>Phone</label>
                                        <input type="text" value={formData.E_PHNO} onChange={(e) => setFormData({ ...formData, E_PHNO: e.target.value })} required />
                                    </div>
                                    <div className="form-group">
                                        <label>Salary</label>
                                        <input type="number" value={formData.E_SAL} onChange={(e) => setFormData({ ...formData, E_SAL: e.target.value })} required />
                                    </div>
                                </div>

                                <div className="form-group">
                                    <label>Email {!editingUser && <span style={{ color: '#00d9ff' }}>(Required for OTP verification)</span>}</label>
                                    <input type="email" value={formData.E_MAIL} onChange={(e) => setFormData({ ...formData, E_MAIL: e.target.value })} required={!editingUser} />
                                </div>

                                <div className="form-group">
                                    <label>Address</label>
                                    <input type="text" value={formData.E_ADD} onChange={(e) => setFormData({ ...formData, E_ADD: e.target.value })} />
                                </div>

                                {!editingUser && (
                                    <div className="form-group">
                                        <label>Join Date</label>
                                        <input type="date" value={formData.E_JDATE} onChange={(e) => setFormData({ ...formData, E_JDATE: e.target.value })} required />
                                    </div>
                                )}

                                <div className="modal-actions">
                                    <button type="button" className="btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
                                    <button type="submit" className="btn-primary" disabled={otpSending}>
                                        {editingUser ? 'Update' : (otpSending ? 'Sending OTP...' : 'Send OTP & Verify')}
                                    </button>
                                </div>
                            </form>
                        )}

                        {/* Step 2: OTP Verification */}
                        {otpStep === 2 && !editingUser && (
                            <form onSubmit={handleVerifyAndCreate}>
                                {error && <div className="alert alert-error">{error}</div>}
                                {success && <div className="alert alert-success">{success}</div>}

                                <div className="otp-verification-container">
                                    <div className="otp-icon">📧</div>
                                    <p className="otp-message">
                                        An OTP has been sent to <strong>{formData.E_MAIL}</strong>.<br />
                                        Please enter the 6-digit code to verify and create the user.
                                    </p>

                                    <div className="form-group">
                                        <label>Enter OTP</label>
                                        <input
                                            type="text"
                                            value={otp}
                                            onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))}
                                            placeholder="Enter 6-digit OTP"
                                            maxLength={6}
                                            style={{ textAlign: 'center', fontSize: '1.5rem', letterSpacing: '8px' }}
                                            autoFocus
                                            required
                                        />
                                    </div>
                                </div>

                                <div className="modal-actions">
                                    <button type="button" className="btn-secondary" onClick={() => setOtpStep(1)}>← Back</button>
                                    <button type="button" className="btn-secondary" onClick={handleResendOtp} disabled={otpSending}>
                                        {otpSending ? 'Sending...' : 'Resend OTP'}
                                    </button>
                                    <button type="submit" className="btn-primary">Verify & Create User</button>
                                </div>
                            </form>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
};

export default Users;
