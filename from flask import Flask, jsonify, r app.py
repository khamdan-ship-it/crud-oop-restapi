from flask import Flask, jsonify, request


class Product:
    def __init__(self, product_id: int, name: str, price: float, stock: int):
        self.id = product_id
        self.name = name
        self.price = price
        self.stock = stock

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "stock": self.stock,
        }


class ProductManager:
    def __init__(self):
        self._products: list[Product] = []
        self._next_id = 1

    def get_all(self) -> list[dict]:
        return [product.to_dict() for product in self._products]

    def get_by_id(self, product_id: int) -> Product | None:
        for product in self._products:
            if product.id == product_id:
                return product
        return None

    def create(self, name: str, price: float, stock: int) -> Product:
        product = Product(self._next_id, name, price, stock)
        self._products.append(product)
        self._next_id += 1
        return product

    def update(self, product_id: int, name=None, price=None, stock=None) -> Product | None:
        product = self.get_by_id(product_id)
        if not product:
            return None
        if name is not None:
            product.name = name
        if price is not None:
            product.price = price
        if stock is not None:
            product.stock = stock
        return product

    def delete(self, product_id: int) -> bool:
        product = self.get_by_id(product_id)
        if not product:
            return False
        self._products.remove(product)
        return True


class ProductAPI:
    def __init__(self):
        self.app = Flask(__name__)
        self.manager = ProductManager()
        self._register_routes()

    def _register_routes(self):
        self.app.add_url_rule("/products", view_func=self.get_products, methods=["GET"])
        self.app.add_url_rule("/products/<int:product_id>", view_func=self.get_product, methods=["GET"])
        self.app.add_url_rule("/products", view_func=self.create_product, methods=["POST"])
        self.app.add_url_rule("/products/<int:product_id>", view_func=self.update_product, methods=["PUT"])
        self.app.add_url_rule("/products/<int:product_id>", view_func=self.delete_product, methods=["DELETE"])

    def get_products(self):
        return jsonify(self.manager.get_all()), 200

    def get_product(self, product_id):
        product = self.manager.get_by_id(product_id)
        if not product:
            return jsonify({"message": "Produk tidak ditemukan"}), 404
        return jsonify(product.to_dict()), 200

    def create_product(self):
        data = request.get_json() or {}
        if not all(k in data for k in ("name", "price", "stock")):
            return jsonify({"message": "Field 'name', 'price', dan 'stock' wajib diisi"}), 400

        product = self.manager.create(data["name"], data["price"], data["stock"])
        return jsonify(product.to_dict()), 201

    def update_product(self, product_id):
        data = request.get_json() or {}
        product = self.manager.update(
            product_id,
            name=data.get("name"),
            price=data.get("price"),
            stock=data.get("stock"),
        )
        if not product:
            return jsonify({"message": "Produk tidak ditemukan"}), 404
        return jsonify(product.to_dict()), 200

    def delete_product(self, product_id):
        if not self.manager.delete(product_id):
            return jsonify({"message": "Produk tidak ditemukan"}), 404
        return jsonify({"message": "Produk berhasil dihapus"}), 200

    def run(self):
        self.app.run(debug=True)


if __name__ == "__main__":
    api = ProductAPI()
    api.run()