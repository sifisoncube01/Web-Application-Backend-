from flask import Flask, render_template, request, redirect, url_for, flash
import json
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'

DATA_FILE = 'history.json'

data = {
    "balance": 0.0,
    "stock": {},
    "history": []
}


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as file:
            try:
                return json.load(file)
            except json.JSONDecodeError:
                return {"balance": 0.0, "stock": {}, "history": []}
    return {"balance": 0.0, "stock": {}, "history": []}


def save_data(data):
    with open(DATA_FILE, 'w') as file:
        json.dump(data, file, indent=4)


@app.route('/')
def index():
    global data
    data = load_data()
    total_stock = sum(data["stock"].values())
    return render_template('index.html',
                           balance=data["balance"],
                           stock_level=total_stock)


@app.route('/submit', methods=['POST'])
def submit():
    global data
    data = load_data()
    form_type = request.form.get('form_type')

    # PURCHASE
    if form_type == 'purchase':
        product = request.form.get('product_name')
        try:
            price = float(request.form.get('unit_price'))
            qty = int(request.form.get('quantity'))
            total_cost = price * qty
        except ValueError:
            flash('Invalid data entered for purchase.', 'error')
            return redirect(url_for('index'))

        if data["balance"] < total_cost:
            flash('Not enough balance to make this purchase.', 'error')
            return redirect(url_for('index'))

        data["balance"] -= total_cost
        data["stock"][product] = data["stock"].get(product, 0) + qty
        data["history"].append(f"♟ Purchased {qty} x {product} for ${total_cost:.2f}")
        save_data(data)
        flash('Purchase recorded successfully!', 'success')

    # SALE
    elif form_type == 'sale':
        product = request.form.get('product_name')
        try:
            price = float(request.form.get('unit_price'))
            qty = int(request.form.get('quantity'))
            total_revenue = price * qty
        except ValueError:
            flash('Invalid data entered for sale.', 'error')
            return redirect(url_for('index'))

        if product not in data["stock"] or data["stock"][product] < qty:
            flash('Not enough stock to sell.', 'error')
            return redirect(url_for('index'))

        data["stock"][product] -= qty
        data["balance"] += total_revenue
        data["history"].append(f"♖ Sold {qty} x {product} for ${total_revenue:.2f}")
        save_data(data)
        flash('Sale recorded successfully!', 'success')

    # BALANCE
    elif form_type == 'balance':
        operation = request.form.get('operation_type')
        try:
            amount = float(request.form.get('amount'))
        except ValueError:
            flash('Invalid amount entered.', 'error')
            return redirect(url_for('index'))

        if operation == 'add':
            data["balance"] += amount
            data["history"].append(f"♕ Balance increased by ${amount:.2f}")
        elif operation == 'subtract':
            if data["balance"] < amount:
                flash('Insufficient funds to subtract.', 'error')
                return redirect(url_for('index'))
            data["balance"] -= amount
            data["history"].append(f"♕ Balance decreased by ${amount:.2f}")
        else:
            flash('Invalid operation type.', 'error')
            return redirect(url_for('index'))

        save_data(data)
        flash('Balance updated successfully!', 'success')

    else:
        flash('Invalid form submission.', 'error')

    return redirect(url_for('index'))


@app.route('/history/')
@app.route('/history/<int:line_from>/<int:line_to>/')
def history(line_from=None, line_to=None):
    data = load_data()
    history = data["history"]

    if line_from is not None and line_to is not None:
        history = history[line_from - 1:line_to]

    return render_template('history.html', history=history)


if __name__ == '__main__':
    app.run(debug=True)
