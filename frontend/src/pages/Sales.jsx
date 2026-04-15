import { useState, useEffect, useRef, useCallback } from 'react';
import { salesAPI, medicinesAPI, customersAPI } from '../services/api';
import './Sales.css';

const Sales = () => {
    const [sales, setSales] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [showInvoice, setShowInvoice] = useState(null);
    const [medicines, setMedicines] = useState([]);
    const [cart, setCart] = useState([]);
    const [quantity, setQuantity] = useState(1);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    // Customer search states
    const [customerSearch, setCustomerSearch] = useState('');
    const [searchResults, setSearchResults] = useState([]);
    const [selectedCustomer, setSelectedCustomer] = useState(null);
    const [showSearchDropdown, setShowSearchDropdown] = useState(false);
    const [searchLoading, setSearchLoading] = useState(false);
    const [showNewCustomerForm, setShowNewCustomerForm] = useState(false);
    const [newCustomer, setNewCustomer] = useState({
        C_FNAME: '',
        C_LNAME: '',
        C_PHNO: '',
        C_AGE: '',
        C_SEX: 'M'
    });
    const [creatingCustomer, setCreatingCustomer] = useState(false);

    // Medicine search states
    const [medicineSearch, setMedicineSearch] = useState('');
    const [filteredMedicines, setFilteredMedicines] = useState([]);
    const [selectedMedicine, setSelectedMedicine] = useState(null);
    const [showMedicineDropdown, setShowMedicineDropdown] = useState(false);

    const searchRef = useRef(null);
    const medicineSearchRef = useRef(null);
    const searchTimeoutRef = useRef(null);

    useEffect(() => {
        loadSales();
        loadMedicines();
    }, []);

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (searchRef.current && !searchRef.current.contains(event.target)) {
                setShowSearchDropdown(false);
            }
            if (medicineSearchRef.current && !medicineSearchRef.current.contains(event.target)) {
                setShowMedicineDropdown(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const loadSales = async () => {
        try {
            const response = await salesAPI.getAll();
            setSales(response.data.sales);
        } catch (error) {
            console.error('Error loading sales:', error);
        } finally {
            setLoading(false);
        }
    };

    const loadMedicines = async () => {
        try {
            const response = await medicinesAPI.getAll();
            setMedicines(response.data.medicines);
        } catch (error) {
            console.error('Error loading medicines:', error);
        }
    };

    // Debounced customer search
    const searchCustomers = useCallback(async (query) => {
        if (!query || query.length < 2) {
            setSearchResults([]);
            setShowSearchDropdown(false);
            return;
        }

        setSearchLoading(true);
        try {
            const response = await customersAPI.search(query);
            setSearchResults(response.data.customers || []);
            setShowSearchDropdown(true);
        } catch (error) {
            console.error('Error searching customers:', error);
            setSearchResults([]);
        } finally {
            setSearchLoading(false);
        }
    }, []);

    const handleCustomerSearchChange = (e) => {
        const value = e.target.value;
        setCustomerSearch(value);
        setSelectedCustomer(null);

        // Clear previous timeout
        if (searchTimeoutRef.current) {
            clearTimeout(searchTimeoutRef.current);
        }

        // Debounce search
        searchTimeoutRef.current = setTimeout(() => {
            searchCustomers(value);
        }, 300);
    };

    const selectCustomer = (customer) => {
        setSelectedCustomer(customer);
        setCustomerSearch(`${customer.full_name} (${customer.C_PHNO})`);
        setShowSearchDropdown(false);
        setShowNewCustomerForm(false);
    };

    const handleCreateNewCustomer = async () => {
        if (!newCustomer.C_FNAME || !newCustomer.C_PHNO || !newCustomer.C_AGE) {
            setError('First name, phone, and age are required');
            return;
        }

        setCreatingCustomer(true);
        setError('');

        try {
            const response = await customersAPI.quickCreate({
                ...newCustomer,
                C_AGE: parseInt(newCustomer.C_AGE)
            });

            // Auto-select the new customer
            const createdCustomer = {
                C_ID: response.data.C_ID,
                full_name: response.data.full_name,
                C_PHNO: newCustomer.C_PHNO
            };
            selectCustomer(createdCustomer);
            setShowNewCustomerForm(false);
            setNewCustomer({ C_FNAME: '', C_LNAME: '', C_PHNO: '', C_AGE: '', C_SEX: 'M' });
            setSuccess('Customer created successfully!');
            setTimeout(() => setSuccess(''), 3000);
        } catch (error) {
            setError(error.response?.data?.detail || 'Failed to create customer');
        } finally {
            setCreatingCustomer(false);
        }
    };

    // Medicine search handler
    const handleMedicineSearch = (value) => {
        setMedicineSearch(value);
        setSelectedMedicine(null);

        if (value.length >= 1) {
            const filtered = medicines.filter(m =>
                m.MED_QTY > 0 &&
                (m.MED_NAME.toLowerCase().includes(value.toLowerCase()) ||
                    m.MED_ID.toString().includes(value))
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
        setMedicineSearch(`${medicine.MED_NAME} - ₹${medicine.MED_PRICE}`);
        setShowMedicineDropdown(false);
    };

    const addToCart = () => {
        if (!selectedMedicine || quantity < 1) return;

        if (quantity > selectedMedicine.MED_QTY) {
            setError(`Only ${selectedMedicine.MED_QTY} units available`);
            return;
        }

        const existingIndex = cart.findIndex(item => item.MED_ID === selectedMedicine.MED_ID);

        if (existingIndex >= 0) {
            const newCart = [...cart];
            newCart[existingIndex].quantity += quantity;
            newCart[existingIndex].total = newCart[existingIndex].quantity * parseFloat(selectedMedicine.MED_PRICE);
            setCart(newCart);
        } else {
            setCart([...cart, {
                MED_ID: selectedMedicine.MED_ID,
                name: selectedMedicine.MED_NAME,
                price: parseFloat(selectedMedicine.MED_PRICE),
                quantity: quantity,
                total: quantity * parseFloat(selectedMedicine.MED_PRICE),
                available: selectedMedicine.MED_QTY
            }]);
        }

        setSelectedMedicine(null);
        setMedicineSearch('');
        setQuantity(1);
        setError('');
    };

    const removeFromCart = (index) => {
        const newCart = cart.filter((_, i) => i !== index);
        setCart(newCart);
    };

    const getCartTotal = () => {
        return cart.reduce((sum, item) => sum + item.total, 0);
    };

    const handleSubmitSale = async () => {
        if (!selectedCustomer || cart.length === 0) {
            setError('Please select a customer and add items');
            return;
        }

        try {
            const saleData = {
                C_ID: selectedCustomer.C_ID,
                items: cart.map(item => ({
                    MED_ID: item.MED_ID,
                    SALE_QTY: item.quantity
                }))
            };

            const response = await salesAPI.create(saleData);
            const saleId = response.data.SALE_ID;

            setSuccess(`Sale completed! Invoice #${saleId}`);
            setShowModal(false);
            setCart([]);
            setSelectedCustomer(null);
            setCustomerSearch('');
            loadSales();
            loadMedicines();

            // Auto-fetch and print invoice
            try {
                const invoiceResponse = await salesAPI.getInvoice(saleId);
                setShowInvoice(invoiceResponse.data);
                // Trigger print after a short delay to allow modal to render
                setTimeout(() => {
                    window.print();
                }, 500);
            } catch (printError) {
                console.error('Error loading invoice for print:', printError);
            }
        } catch (error) {
            setError(error.response?.data?.detail || 'Sale failed');
        }
    };

    const viewInvoice = async (saleId) => {
        try {
            const response = await salesAPI.getInvoice(saleId);
            setShowInvoice(response.data);
        } catch (error) {
            console.error('Error loading invoice:', error);
        }
    };

    const resetModal = () => {
        setShowModal(false);
        setCart([]);
        setSelectedCustomer(null);
        setCustomerSearch('');
        setShowNewCustomerForm(false);
        setShowSearchDropdown(false);
        setSelectedMedicine(null);
        setMedicineSearch('');
        setShowMedicineDropdown(false);
        setError('');
    };

    if (loading) {
        return (
            <div className="loading-container">
                <div className="spinner"></div>
                <p>Loading sales...</p>
            </div>
        );
    }

    return (
        <div className="page-container">
            <div className="page-header">
                <h1>🛒 Sales & Billing</h1>
                <button className="btn-primary" onClick={() => setShowModal(true)}>
                    <span>+</span> New Sale
                </button>
            </div>

            {success && <div className="alert alert-success">{success}</div>}
            {error && !showModal && <div className="alert alert-error">{error}</div>}

            <div className="table-container">
                <table className="data-table">
                    <thead>
                        <tr>
                            <th>Invoice #</th>
                            <th>Date</th>
                            <th>Time</th>
                            <th>Customer</th>
                            <th>Items</th>
                            <th>Total (₹)</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {sales.map(sale => (
                            <tr key={sale.SALE_ID}>
                                <td>#{sale.SALE_ID}</td>
                                <td>{sale.S_DATE ? new Date(sale.S_DATE).toLocaleDateString() : '-'}</td>
                                <td>{sale.S_TIME || '-'}</td>
                                <td>{sale.customer_name}</td>
                                <td>{sale.items?.length || 0} items</td>
                                <td>₹{parseFloat(sale.TOTAL_AMT || 0).toFixed(2)}</td>
                                <td>
                                    <button className="btn-edit" onClick={() => viewInvoice(sale.SALE_ID)}>
                                        View Invoice
                                    </button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>

                {sales.length === 0 && (
                    <div className="no-data">No sales yet</div>
                )}
            </div>

            {/* New Sale Modal */}
            {showModal && (
                <div className="modal-overlay" onClick={resetModal}>
                    <div className="modal sale-modal" onClick={e => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>New Sale</h2>
                            <button className="modal-close" onClick={resetModal}>×</button>
                        </div>

                        <div className="sale-content">
                            <div className="sale-form">
                                {/* Customer Search Section */}
                                <div className="form-group customer-search-section" ref={searchRef}>
                                    <label>Customer</label>

                                    {!showNewCustomerForm ? (
                                        <>
                                            <div className="customer-search-wrapper">
                                                <input
                                                    type="text"
                                                    value={customerSearch}
                                                    onChange={handleCustomerSearchChange}
                                                    onFocus={() => customerSearch.length >= 2 && setShowSearchDropdown(true)}
                                                    placeholder="Search by name or phone..."
                                                    className="customer-search-input"
                                                />
                                                {searchLoading && <div className="search-spinner"></div>}
                                                {selectedCustomer && (
                                                    <span className="customer-selected-badge">✓</span>
                                                )}
                                            </div>

                                            {/* Search Results Dropdown */}
                                            {showSearchDropdown && (
                                                <div className="search-dropdown">
                                                    {searchResults.length > 0 ? (
                                                        <>
                                                            {searchResults.map(customer => (
                                                                <div
                                                                    key={customer.C_ID}
                                                                    className="search-result-item"
                                                                    onClick={() => selectCustomer(customer)}
                                                                >
                                                                    <span className="customer-name">{customer.full_name}</span>
                                                                    <span className="customer-phone">{customer.C_PHNO}</span>
                                                                </div>
                                                            ))}
                                                        </>
                                                    ) : (
                                                        <div className="no-results">No customers found</div>
                                                    )}
                                                    <div
                                                        className="create-new-option"
                                                        onClick={() => {
                                                            setShowNewCustomerForm(true);
                                                            setShowSearchDropdown(false);
                                                            // Pre-fill name if search looks like a name
                                                            if (customerSearch && !/^\d+$/.test(customerSearch)) {
                                                                const parts = customerSearch.split(' ');
                                                                setNewCustomer(prev => ({
                                                                    ...prev,
                                                                    C_FNAME: parts[0] || '',
                                                                    C_LNAME: parts.slice(1).join(' ') || ''
                                                                }));
                                                            } else if (/^\d+$/.test(customerSearch)) {
                                                                setNewCustomer(prev => ({
                                                                    ...prev,
                                                                    C_PHNO: customerSearch
                                                                }));
                                                            }
                                                        }}
                                                    >
                                                        <span>+ Create New Customer</span>
                                                    </div>
                                                </div>
                                            )}

                                            {/* Quick Create Button when no dropdown */}
                                            {!showSearchDropdown && !selectedCustomer && (
                                                <button
                                                    type="button"
                                                    className="btn-create-new"
                                                    onClick={() => setShowNewCustomerForm(true)}
                                                >
                                                    + New Customer
                                                </button>
                                            )}
                                        </>
                                    ) : (
                                        /* Inline New Customer Form */
                                        <div className="new-customer-form">
                                            <div className="form-row">
                                                <input
                                                    type="text"
                                                    placeholder="First Name *"
                                                    value={newCustomer.C_FNAME}
                                                    onChange={(e) => setNewCustomer({ ...newCustomer, C_FNAME: e.target.value })}
                                                />
                                                <input
                                                    type="text"
                                                    placeholder="Last Name"
                                                    value={newCustomer.C_LNAME}
                                                    onChange={(e) => setNewCustomer({ ...newCustomer, C_LNAME: e.target.value })}
                                                />
                                            </div>
                                            <div className="form-row">
                                                <input
                                                    type="tel"
                                                    placeholder="Phone Number *"
                                                    value={newCustomer.C_PHNO}
                                                    onChange={(e) => setNewCustomer({ ...newCustomer, C_PHNO: e.target.value })}
                                                />
                                                <input
                                                    type="number"
                                                    placeholder="Age *"
                                                    value={newCustomer.C_AGE}
                                                    onChange={(e) => setNewCustomer({ ...newCustomer, C_AGE: e.target.value })}
                                                />
                                                <select
                                                    value={newCustomer.C_SEX}
                                                    onChange={(e) => setNewCustomer({ ...newCustomer, C_SEX: e.target.value })}
                                                >
                                                    <option value="M">Male</option>
                                                    <option value="F">Female</option>
                                                </select>
                                            </div>
                                            <div className="form-actions">
                                                <button
                                                    type="button"
                                                    className="btn-cancel"
                                                    onClick={() => {
                                                        setShowNewCustomerForm(false);
                                                        setNewCustomer({ C_FNAME: '', C_LNAME: '', C_PHNO: '', C_AGE: '', C_SEX: 'M' });
                                                    }}
                                                >
                                                    Cancel
                                                </button>
                                                <button
                                                    type="button"
                                                    className="btn-add"
                                                    onClick={handleCreateNewCustomer}
                                                    disabled={creatingCustomer}
                                                >
                                                    {creatingCustomer ? 'Creating...' : 'Create & Select'}
                                                </button>
                                            </div>
                                        </div>
                                    )}
                                </div>

                                <div className="add-item-row">
                                    <div className="medicine-search-wrapper" ref={medicineSearchRef}>
                                        <input
                                            type="text"
                                            value={medicineSearch}
                                            onChange={(e) => handleMedicineSearch(e.target.value)}
                                            onFocus={() => medicineSearch.length >= 1 && setShowMedicineDropdown(true)}
                                            placeholder="Search medicine..."
                                            className="medicine-search-input"
                                        />
                                        {selectedMedicine && (
                                            <span className="medicine-selected-badge">✓</span>
                                        )}
                                        {showMedicineDropdown && (
                                            <div className="search-dropdown medicine-dropdown">
                                                {filteredMedicines.length > 0 ? (
                                                    filteredMedicines.slice(0, 10).map(m => (
                                                        <div
                                                            key={m.MED_ID}
                                                            className="search-result-item"
                                                            onClick={() => selectMedicine(m)}
                                                        >
                                                            <span className="medicine-name">{m.MED_NAME}</span>
                                                            <span className="medicine-info">₹{m.MED_PRICE} | Stock: {m.MED_QTY}</span>
                                                        </div>
                                                    ))
                                                ) : (
                                                    <div className="no-results">No medicines found</div>
                                                )}
                                            </div>
                                        )}
                                    </div>
                                    <input
                                        type="number"
                                        min="1"
                                        value={quantity}
                                        onChange={(e) => setQuantity(parseInt(e.target.value) || 1)}
                                        placeholder="Qty"
                                    />
                                    <button className="btn-add" onClick={addToCart}>Add</button>
                                </div>

                                {error && <div className="alert alert-error">{error}</div>}

                                <div className="cart">
                                    <h3>Cart Items</h3>
                                    {cart.length === 0 ? (
                                        <p className="empty-cart">No items added</p>
                                    ) : (
                                        <table className="cart-table">
                                            <thead>
                                                <tr>
                                                    <th>Item</th>
                                                    <th>Price</th>
                                                    <th>Qty</th>
                                                    <th>Total</th>
                                                    <th></th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {cart.map((item, idx) => (
                                                    <tr key={idx}>
                                                        <td>{item.name}</td>
                                                        <td>₹{item.price.toFixed(2)}</td>
                                                        <td>{item.quantity}</td>
                                                        <td>₹{item.total.toFixed(2)}</td>
                                                        <td>
                                                            <button className="btn-remove" onClick={() => removeFromCart(idx)}>×</button>
                                                        </td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>
                                    )}
                                </div>

                                <div className="cart-total">
                                    <span>Grand Total:</span>
                                    <span className="total-amount">₹{getCartTotal().toFixed(2)}</span>
                                </div>

                                <button
                                    className="btn-primary btn-full"
                                    onClick={handleSubmitSale}
                                    disabled={cart.length === 0 || !selectedCustomer}
                                >
                                    Complete Sale
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Invoice Modal */}
            {showInvoice && (
                <div className="modal-overlay" onClick={() => setShowInvoice(null)}>
                    <div className="modal invoice-modal" onClick={e => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>Invoice #{showInvoice.invoice_number}</h2>
                            <button className="modal-close" onClick={() => setShowInvoice(null)}>×</button>
                        </div>

                        <div className="invoice-content">
                            <div className="invoice-header">
                                <h1>💊 MediCore</h1>
                                <p>Pharmacy Management System</p>
                            </div>

                            <div className="invoice-info">
                                <div>
                                    <strong>Customer:</strong> {showInvoice.customer_name}<br />
                                    <strong>Phone:</strong> {showInvoice.customer_phone}
                                </div>
                                <div>
                                    <strong>Date:</strong> {showInvoice.sale_date}<br />
                                    <strong>Pharmacist:</strong> {showInvoice.pharmacist_name}
                                </div>
                            </div>

                            <table className="invoice-table">
                                <thead>
                                    <tr>
                                        <th>Item</th>
                                        <th>Qty</th>
                                        <th>Price</th>
                                        <th>Total</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {showInvoice.items?.map((item, idx) => (
                                        <tr key={idx}>
                                            <td>{item.medicine_name}</td>
                                            <td>{item.SALE_QTY}</td>
                                            <td>₹{parseFloat(item.unit_price).toFixed(2)}</td>
                                            <td>₹{parseFloat(item.TOT_PRICE).toFixed(2)}</td>
                                        </tr>
                                    ))}
                                </tbody>
                                <tfoot>
                                    <tr>
                                        <td colSpan="3"><strong>Grand Total</strong></td>
                                        <td><strong>₹{parseFloat(showInvoice.total).toFixed(2)}</strong></td>
                                    </tr>
                                </tfoot>
                            </table>

                            <button className="btn-primary" onClick={() => window.print()}>
                                Print Invoice
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Sales;
