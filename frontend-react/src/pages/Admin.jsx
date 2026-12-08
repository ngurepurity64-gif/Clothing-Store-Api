function Admin({
  isAdmin,
  addItemForm,
  setAddItemForm,
  handleAddItem,
  requests,
  updateRequestStatus,
  customers,
  orders,
  clothes,
  handleMarkOrderPaid,
}) {
  if (!isAdmin) {
    return (
      <section className="admin-section">
        <div className="section-heading">
          <h2>Access Restricted</h2>
          <p>You must be an administrator to view this page.</p>
        </div>
      </section>
    );
  }

  return (
    <>
      {/* Add Clothing */}
      <section className="admin-section" id="add-item">
        <div className="section-heading">
          <span className="eyebrow">ADMINISTRATION</span>
          <h2>Add New Clothing</h2>
        </div>

        <form className="content-card admin-form" onSubmit={handleAddItem}>
          {Object.keys(addItemForm).map((field) => (
            <label key={field}>
              {field.charAt(0).toUpperCase() + field.slice(1)}
              <input
                required
                type={
                  field === "quantity" || field === "price" ? "number" : "text"
                }
                min={
                  field === "quantity" || field === "price" ? "0" : undefined
                }
                value={addItemForm[field]}
                onChange={(event) =>
                  setAddItemForm({
                    ...addItemForm,
                    [field]: event.target.value,
                  })
                }
              />
            </label>
          ))}

          <button className="form-button" type="submit">
            Add Item
          </button>
        </form>
      </section>

      {/* Manage Item Requests */}
      <section className="admin-section" id="manage-item-requests">
        <div className="section-heading">
          <span className="eyebrow">CUSTOMER SUGGESTIONS</span>
          <h2>Manage Item Requests</h2>
        </div>

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Item</th>
                <th>Description</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {requests.map((request) => (
                <tr key={request.request_id}>
                  <td>{request.item_name}</td>
                  <td>{request.description}</td>
                  <td>{request.status}</td>
                  <td>
                    <select
                      value={request.status || "Pending"}
                      onChange={(event) =>
                        updateRequestStatus(
                          request.request_id,
                          event.target.value,
                        )
                      }
                    >
                      <option value="Pending">Pending</option>
                      <option value="Accepted">Accepted</option>
                      <option value="Rejected">Rejected</option>
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Manage Customers */}
      <section className="admin-section" id="manage-customers">
        <div className="section-heading">
          <span className="eyebrow">CUSTOMER RELATIONSHIPS</span>
          <h2>Manage Customers</h2>
        </div>

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Phone</th>
              </tr>
            </thead>

            <tbody>
              {customers.map((customer) => (
                <tr key={customer.customer_id}>
                  <td>{customer.name}</td>
                  <td>{customer.email}</td>
                  <td>{customer.phone}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Manage Orders */}
      <section className="admin-section" id="manage-orders">
        <div className="section-heading">
          <span className="eyebrow">STORE ACTIVITY</span>
          <h2>Manage Orders</h2>
        </div>

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Order ID</th>
                <th>Customer</th>
                <th>Email</th>
                <th>Order Date</th>
                <th>Items</th>
                <th>Payment Method</th>
                <th>Payment Status</th>
                <th>Payment Confirmed At</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {orders.map((order) => {
                const customer = customers.find(
                  (item) => item.customer_id === order.customer_id,
                );

                return (
                  <tr key={order.order_id}>
                    <td>#{order.order_id}</td>
                    <td>{customer?.name || "Customer not found"}</td>
                    <td>{customer?.email || "—"}</td>
                    <td>{order.order_date}</td>

                    <td>
                      {order.items?.map((item) => {
                        const clothing = clothes.find(
                          (product) =>
                            (product.clothing_id ?? product.id) ===
                            item.clothing_id,
                        );

                        return (
                          <div key={item.order_item_id}>
                            {clothing?.name || `Clothing #${item.clothing_id}`}{" "}
                            × {item.quantity}
                          </div>
                        );
                      })}
                    </td>

                    <td>{order.payment_method || "—"}</td>

                    <td>{order.payment_status || "Unpaid"}</td>

                    <td>
                      {order.payment_confirmed_at
                        ? new Intl.DateTimeFormat("en-KE", {
                            dateStyle: "medium",
                            timeStyle: "short",
                            timeZone: "Africa/Nairobi",
                          }).format(new Date(order.payment_confirmed_at))
                        : "Not yet paid"}
                    </td>
                    <td>
                      {order.payment_status === "Paid" ? (
                        <span>Paid</span>
                      ) : (
                        <button
                          className="form-button"
                          type="button"
                          onClick={() => handleMarkOrderPaid(order.order_id)}
                        >
                          Mark as Paid
                        </button>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}

export default Admin;
