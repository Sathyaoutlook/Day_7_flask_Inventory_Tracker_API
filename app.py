from flask import Flask, request, jsonify

app = Flask(__name__)

inventory_items = []
item_id_counter = 1
QUANTITY_THRESHOLD = 10

@app.route('/inventory', methods=['GET'])
def get_inventory_items():
    return jsonify(inventory_items)

@app.route('/inventory', methods=['POST'])
def add_inventory_item():
    global item_id_counter
    data = request.get_json()
    
    required_fields = ['item_name', 'quantity', 'category']
    if not all(k in data for k in required_fields):
        return jsonify({"error": f"Missing required fields: {', '.join(required_fields)}"}), 400
    
    try:
        quantity = int(data['quantity'])
        if quantity < 0:
            raise ValueError("Quantity cannot be negative.")
    except (ValueError, TypeError):
        return jsonify({"error": "Quantity must be a non-negative integer."}), 400

    new_item = {
        "id": item_id_counter,
        "item_name": data['item_name'],
        "quantity": quantity,
        "category": data['category']
    }
    inventory_items.append(new_item)
    item_id_counter += 1
    return jsonify(new_item), 201

@app.route('/inventory/<int:item_id>', methods=['GET'])
def get_inventory_item(item_id):
    item = next((i for i in inventory_items if i['id'] == item_id), None)
    if item:
        return jsonify(item)
    return jsonify({"error": "Item not found"}), 404

@app.route('/inventory/<int:item_id>', methods=['PUT'])
def update_inventory_item(item_id):
    item = next((i for i in inventory_items if i['id'] == item_id), None)
    if not item:
        return jsonify({"error": "Item not found"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided for update"}), 400

    if 'quantity' in data:
        try:
            new_quantity = int(data['quantity'])
            if new_quantity < 0:
                return jsonify({"error": "Quantity cannot be negative."}), 400
            item['quantity'] = new_quantity
        except (ValueError, TypeError):
            return jsonify({"error": "Quantity must be an integer."}), 400

    if 'item_name' in data:
        item['item_name'] = data['item_name']
    if 'category' in data:
        item['category'] = data['category']
    
    response = item.copy()
    if item['quantity'] < QUANTITY_THRESHOLD:
        response['warning'] = f"Quantity for {item['item_name']} is below threshold ({QUANTITY_THRESHOLD}). Current: {item['quantity']}"
    
    return jsonify(response)

@app.route('/inventory/<int:item_id>', methods=['DELETE'])
def delete_inventory_item(item_id):
    global inventory_items
    initial_len = len(inventory_items)
    inventory_items = [i for i in inventory_items if i['id'] != item_id]
    if len(inventory_items) < initial_len:
        return jsonify({"message": "Item deleted from inventory"}), 200
    return jsonify({"error": "Item not found"}), 404

if __name__ == '__main__':
    app.run(debug=True)