import streamlit as st
import pandas as pd

st.set_page_config(page_title="SAP O2C Project", layout="wide")

# setting up session state variables
if 'current_step' not in st.session_state:
    st.session_state.current_step = 0
if 'app_data' not in st.session_state:
    st.session_state.app_data = {}
if 'generated_docs' not in st.session_state:
    st.session_state.generated_docs = {}

# move master data to session state so we can dynamically add items
if 'cust_data' not in st.session_state:
    st.session_state.cust_data = {
        "CUST-1001": {"name": "Alpha Tech Solutions", "location": "NY", "terms": "Net 30"},
        "CUST-1002": {"name": "Beta Retailers", "location": "IL", "terms": "Pay in 14 days"}
    }

if 'prod_data' not in st.session_state:
    st.session_state.prod_data = {
        "MAT-LPT-001": {"name": "TechNova ProBook 15", "price": 1200.00},
        "MAT-SPH-002": {"name": "TechNova Smart X", "price": 800.00},
        "MAT-ACC-003": {"name": "Wireless Earbuds", "price": 150.00}
    }

def go_next():
    st.session_state.current_step += 1
    
def restart():
    st.session_state.current_step = 0
    st.session_state.app_data = {}
    st.session_state.generated_docs = {}

st.sidebar.title("Options")
if st.sidebar.button("Restart Project"):
    restart()
    st.rerun()

# new feature: add items to master data dynamically
with st.sidebar.expander("Add New Product"):
    new_id = st.text_input("Product ID", value="MAT-NEW-01")
    new_name = st.text_input("Product Name")
    new_price = st.number_input("Base Price", min_value=1.0, value=100.0)
    if st.button("Add Item"):
        if new_name and new_id:
            st.session_state.prod_data[new_id] = {"name": new_name, "price": new_price}
            st.success("Item added successfully!")
            st.rerun()

st.sidebar.write("--- Document Flow ---")
steps_list = ["Home", "1. Inquiry", "2. Quotation", "3. Sales Order", "4. Delivery & PGI", "5. Billing", "6. Payment"]

# showing progress in sidebar
for idx, s_name in enumerate(steps_list):
    if idx == 0: 
        continue
    if st.session_state.current_step > idx:
        st.sidebar.write(f"[DONE] {s_name}")
    elif st.session_state.current_step == idx:
        st.sidebar.write(f"-> {s_name} (Current)")
    else:
        st.sidebar.write(f"[ ] {s_name}")

st.title("SAP SD Order-to-Cash Simulation")
st.write(f"**Current Phase:** {steps_list[st.session_state.current_step]}")
st.write("---")

# home section
if st.session_state.current_step == 0:
    st.subheader("Project Introduction")
    st.write("This is a simulation model for the SAP Sales & Distribution (SD) module.")
    st.write("It demonstrates the O2C cycle step by step:")
    st.write("Inquiry -> Quotation -> Sales Order -> Delivery -> Billing -> Payment")
    
    if st.button("Start Simulation"):
        go_next()
        st.rerun()

# step 1 - inquiry
elif st.session_state.current_step == 1:
    st.subheader("Create Inquiry (VA11)")
    st.write("Simulating customer inquiry for products.")
    
    c1, c2 = st.columns(2)
    with c1:
        sel_cust = st.selectbox("Select Customer", list(st.session_state.cust_data.keys()))
    with c2:
        sel_prod = st.selectbox("Select Product", list(st.session_state.prod_data.keys()))
        
    inp_qty = st.number_input("Quantity", min_value=1, value=50)
    
    if st.button("Save Inquiry"):
        # save details to session
        st.session_state.app_data['cust'] = sel_cust
        st.session_state.app_data['prod'] = sel_prod
        st.session_state.app_data['qty'] = inp_qty
        
        p = st.session_state.prod_data[sel_prod]['price']
        st.session_state.app_data['base_val'] = p * inp_qty
        
        st.session_state.generated_docs['INQ'] = "100001"
        st.success("Inquiry created. Doc No: 100001")
        go_next()
        st.rerun()

# step 2 - quotation
elif st.session_state.current_step == 2:
    st.subheader("Create Quotation (VA21)")
    st.write(f"Ref: Inquiry {st.session_state.generated_docs['INQ']}")
    
    customer_name = st.session_state.cust_data[st.session_state.app_data['cust']]['name']
    product_name = st.session_state.prod_data[st.session_state.app_data['prod']]['name']
    val = st.session_state.app_data['base_val']
    q = st.session_state.app_data['qty']
    
    # apply a fixed 5% discount for the project scenario
    disc = val * 0.05
    net_val = val - disc
    
    st.write("Applying a 5% discount (condition type K004).")
    
    data = {
        "Customer": [customer_name],
        "Product": [product_name],
        "Qty": [q],
        "Gross": [val],
        "Discount": [disc],
        "Net total": [net_val]
    }
    st.table(pd.DataFrame(data))

    if st.button("Save Quotation"):
        st.session_state.app_data['net_val'] = net_val
        st.session_state.generated_docs['QTN'] = "200001"
        st.success("Quotation created. Doc No: 200001")
        go_next()
        st.rerun()

# step 3 - sales order
elif st.session_state.current_step == 3:
    st.subheader("Create Sales Order (VA01)")
    st.write(f"Ref: Quotation {st.session_state.generated_docs['QTN']}")
    
    po_num = st.text_input("Customer PO Number", value="PO-998877")
    
    if st.button("Confirm Sales Order"):
        st.session_state.app_data['po'] = po_num
        st.session_state.generated_docs['SO'] = "500001"
        st.success("Sales order saved. Doc No: 500001")
        go_next()
        st.rerun()

# step 4 - delivery
elif st.session_state.current_step == 4:
    st.subheader("Outbound Delivery & PGI (VL01N)")
    st.write(f"Ref: Sales Order {st.session_state.generated_docs['SO']}")
    st.write("Simulating warehouse packing and post goods issue.")
    
    st.write(f"Total items to pick: {st.session_state.app_data['qty']}")
    
    if st.button("Post Goods Issue"):
        st.session_state.generated_docs['DEL'] = "800001"
        st.success("Delivery created and PGI completed. Doc No: 800001")
        go_next()
        st.rerun()

# step 5 - billing
elif st.session_state.current_step == 5:
    st.subheader("Create Billing Document (VF01)")
    st.write(f"Ref: Delivery {st.session_state.generated_docs['DEL']}")
    
    n_val = st.session_state.app_data['net_val']
    tax_amt = n_val * 0.05
    final_amt = n_val + tax_amt
    
    inv_data = {
        "Net Amount": [n_val],
        "Tax (5%)": [tax_amt],
        "Total Payable": [final_amt]
    }
    st.table(pd.DataFrame(inv_data))
    
    if st.button("Create Invoice"):
        st.session_state.app_data['final_amt'] = final_amt
        st.session_state.generated_docs['INV'] = "900001"
        st.success("Invoice generated. Doc No: 900001")
        go_next()
        st.rerun()

# step 6 - payment
elif st.session_state.current_step == 6:
    st.subheader("Incoming Payment (F-28)")
    st.write(f"Clearing invoice: {st.session_state.generated_docs['INV']}")
    
    amt = st.session_state.app_data['final_amt']
    st.write(f"Amount due: {amt}")
    
    paid = st.number_input("Amount to pay", value=float(amt))
    
    if st.button("Post Payment"):
        if paid == amt:
            st.session_state.generated_docs['FI'] = "1400001"
            st.success("Payment received. FI Doc No: 1400001")
            st.write("Process completed successfully.")
        else:
            st.error("Please enter the exact amount.")
