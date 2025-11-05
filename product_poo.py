from pathlib import Path
import json

# Product
class Product:
    """
    Clase para el manejo de los productos, incluyendo carga, guardado
    y manipulación de stock.
    """
    # Ruta de productos. Usamos un atributo de clase para la ruta.
    PRODUCTS_PATH = Path("files") / "products.json"

    def __init__(self):
        """Inicializa el Product y carga los productos."""
        # Llama a _load_products, que inicializa self._products
        self._products = self._load_products()


    def _get_initial_products(self):
        """Retorna la lista inicial de productos por defecto."""
        return [
            {"id": 1, "name": "Camisa", "price": 25.5, "stock": 40},
            {"id": 2, "name": "Pantalón", "price": 50.0, "stock": 30},
            {"id": 3, "name": "Zapatos", "price": 75.99, "stock": 20},
            {"id": 4, "name": "Medias", "price": 15.99, "stock": 30},
            {"id": 5, "name": "Gorra", "price": 10, "stock": 25},
        ]

    def _load_products(self):
        """
        Carga productos desde PRODUCTS_PATH. Si no existe, crea uno inicial.

        Return:
            list: Lista de diccionarios de productos.
        """
        # Validar ruta productos.
        self.PRODUCTS_PATH.parent.mkdir(exist_ok=True)

        # Crear productos si no existen.
        if not self.PRODUCTS_PATH.exists():
            initial = self._get_initial_products()
            self._products = initial

            # Guardar productos en JSON. Ahora se llama sin argumentos
            self._save_products()

            # Retornar productos iniciales
            return initial

        # Cargar productos desde JSON.
        try:
            with self.PRODUCTS_PATH.open("r", encoding="utf-8") as f:
                data = json.load(f)
                return data
        except (json.JSONDecodeError, OSError):
            print(f"\n❌ Error: El archivo '{self.PRODUCTS_PATH}' contiene JSON mal formado y no se pudo cargar.")
            return []

    def get_products(self):
            """
            Obtener el historial de compras completo.

            Return:
                list: Una copia de la lista de diccionarios de compras.
            """
            # Retornar copia _products
            return self._products.copy()

    def _save_products(self):
        """
        Guarda la lista de productos actual (self._products) en formato JSON.
        No acepta argumentos, ya que opera sobre el atributo interno de la instancia.
        """
        # Validar ruta productos.
        self.PRODUCTS_PATH.parent.mkdir(exist_ok=True)

        # Guardar los productos en el JSON.
        try:
            with self.PRODUCTS_PATH.open("w", encoding="utf-8") as f:
                # Accede al atributo interno self._products
                json.dump(self._products, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Error al guardar productos en '{self.PRODUCTS_PATH}': {type(e).__name__} - {e}")


    def find_product(self, product_id):
        """
        Buscar un producto por id dentro de la lista de productos.

        Args:
            products_list (list): La lista donde buscar.
            product_id (int): ID del producto a buscar.

        Return:
            dict or None: El diccionario del producto o None si no se encuentra.
        """
        # Validar productos.
        if not self._products:
            return None

        # Buscar producto por ID.
        for product in self._products:
            if product.get("id") == product_id:
                return product

        return None


    def reduce_stock(self, product_id, qty):
        """
        Disminuye el stock del producto.

        Args:
            products_list (list): Lista de diccionarios de productos.
            product_id (int): ID del producto cuyo stock se debe reducir.
            qty (int): Cantidad a reducir.

        Return:
            bool: True si el stock se redujo con éxito, False en caso contrario.
        """
        # Buscar producto por ID.
        product = self.find_product(product_id)

        # Validar producto y cantidad.
        if not product or qty <= 0:
            return False

        # Validar stock.
        if product.get("stock", 0) >= qty:
            product["stock"] = product.get("stock", 0) - qty
            return True
        # Stock insuficiente.
        return False


    def increase_stock(self, product_id, qty):
        """
        Aumenta stock del producto.

        Args:
            products_list (list): Lista de diccionarios de productos.
            product_id (int): ID del producto cuyo stock se debe aumentar.
            qty (int): Cantidad a aumentar.

        Return:
            bool: True si el stock se aumentó con éxito, False en caso contrario
        """
        # Buscar producto por ID.
        product = self.find_product(product_id)

        # Validar producto y cantidad.
        if not product or qty <= 0:
            return False

        # Aumentar stock.
        product["stock"] = product.get("stock", 0) + qty
        return True
