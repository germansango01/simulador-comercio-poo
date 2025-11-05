from product_poo import Product
from cart_poo import Cart

class utils:
    """
    Clase para manejar toda la interacción con el usuario (presentación y entrada de datos).
    Depende de Product y Cart para la lógica de negocio.
    """
    def __init__(self, product_manager: Product, shopping_cart: Cart):
        """
        Inicializa la interfaz con referencias a los gestores de datos.
        """
        self._product_manager = product_manager
        self._shopping_cart = shopping_cart


    def show_menu(self) -> None:
        """
        Muestra el menú principal con las opciones disponibles.
        """
        print("\n" + "=" * 50)
        print(f"{' ' * 15}MENÚ PRINCIPAL")
        print("=" * 50)
        print("1 - Listar productos.")
        print("2 - Añadir al carrito.")
        print("3 - Eliminar del carrito.")
        print("4 - Finalizar compra.")
        print("5 - Salir.")
        print("-" * 50)


    def get_option(self, mensaje: str, minimo: int, maximo: int) -> int:
        """
        Solicita al usuario una opción numérica y valida que esté dentro de un rango.
        """
        while True:
            try:
                valor = int(input(mensaje))
                if valor < minimo or valor > maximo:
                    print(f"❌ Debes ingresar un número {minimo} - {maximo}.")
                    continue
                return valor
            except ValueError:
                print("❌ Entrada inválida. Introduce un número válido.")
            except (EOFError, KeyboardInterrupt):
                print("\n ⚠️ Entrada interrumpida por el usuario.")
                raise


    def show_products_list(self) -> None:
        """
        Muestra la lista de productos disponibles con stock > 0.
        """
        # Usamos el Product para obtener los datos
        products = self._product_manager.get_products()

        if not products:
            print("-" * 50)
            print("\nNo hay productos disponibles en este momento.\n")
            print("-" * 50)
            return

        # Mostrar los productos disponibles.
        print("\n" + "=" * 50)
        print(f"{' ' * 10}Productos Disponibles")
        print("=" * 50)
        print(f"{'Id':<5} {'Producto':<25} {'Precio':<10} {'Stock':<10}")
        print("-" * 50)

        available_count = 0
        for product in products:
            if product['stock'] > 0:
                available_count += 1
                # Usamos el formato de moneda estándar €
                print(f"{product['id']:<5} {product['name']:<25} €{product['price']:<10.2f} {product['stock']:<10}")

        if available_count == 0:
            print("\nNo hay productos con stock actualmente.\n")

        print("-" * 50)


    def add_product_to_cart(self):
        """
        Interfaz para añadir productos al carrito.
        """
        self.show_products_list()
        products = self._product_manager.get_products()

        if not products:
            return False

        # --- 1. Seleccionar ID ---
        select_id = None
        while True:
            try:
                input_id = input("Ingresa el Id del producto a ingresar al carrito (o presiona Enter para cancelar): ").strip()
                if not input_id:
                    print("▶️ Acción cancelada por el usuario.")
                    return False

                select_id = int(input_id)
                product = self._product_manager.find_product(select_id)

                if not product:
                    print(f"❌ El producto con Id {select_id} no está disponible. Intenta de nuevo.")
                    continue
                break
            except ValueError:
                print("❌ Entrada no válida. Ingresa solo números para el ID del producto.")
            except (EOFError, KeyboardInterrupt):
                print("\n ⚠️ Entrada interrumpida por el usuario.")
                return False

        # --- Seleccionar Cantidad ---
        amount = None
        max_stock = product.get("stock", 0)
        while True:
            try:
                amount = int(input(f'Ingrese cantidad a comprar (disponibles: {max_stock}): ').strip())
                if amount < 1:
                    print("❌ Debes ingresar una cantidad mínima de 1.")
                    continue
                # La validación de stock ahora es más estricta ANTES de llamar a add_to_cart
                # para mejorar la UX, aunque Cart también la validará.
                if amount > max_stock:
                    print(f"❌ Stock insuficiente. Cantidad disponible: {max_stock}")
                    continue
                break
            except ValueError:
                print("❌ Entrada inválida. Introduce un número válido.")
            except (EOFError, KeyboardInterrupt):
                print("\n⚠️ Entrada interrumpida por el usuario.")
                return False

        # --- Agregar al carrito ---
        add_cart = self._shopping_cart.add_to_cart(product["id"], amount)

        if add_cart:
            print(f"\n✅ Añadido al carrito: {product['name']} x {amount}")
            return True
        else:
            print("\n❌ No se pudo añadir al carrito (Stock insuficiente o error interno).")
            return False


    def remove_product_from_cart(self):
        """
        Interfaz para eliminar productos del carrito.
        """
        # Usamos el Cart para obtener los ítems
        current_cart_items = self._shopping_cart.get_items()

        if not current_cart_items:
            print("\nEl carrito está vacío.")
            return False

        # --- 1. Mostrar ítems del carrito ---
        print("\nContenido del carrito:")
        print("-" * 50)
        print(f"{'Id':<5} {'Producto':<22} {'Precio':<10} {'Cantidad':<10}")
        print("-" * 50)
        item_map = {} # Mapa para búsqueda rápida
        for item in current_cart_items:
            item_map[item["id"]] = item
            print(f"{item['id']:<5} {item['name']:<22} €{item['price']:<10.2f} {item['quantity']:<10}")
        print("-" * 50)

        # --- 2. Seleccionar ID Producto ---
        product_id = None
        item_found = None
        while True:
            try:
                input_id = input("Ingresa el Id del producto a eliminar (o presiona Enter para cancelar): ").strip()

                if not input_id:
                    print("▶️ Acción cancelada por el usuario.")
                    return False

                product_id = int(input_id)
                item_found = item_map.get(product_id)

                if not item_found:
                    print(f"⚠️ El producto con ID {product_id} no se encuentra en el carrito. Intenta de nuevo.")
                    continue
                break
            except ValueError:
                print("❌ Entrada inválida. Ingresa un número válido para el ID.")
            except (EOFError, KeyboardInterrupt):
                print("\n ⚠️ Entrada interrumpida por el usuario.")
                return False

        # --- 3. Seleccionar Cantidad a Eliminar ---
        qty_remove = None
        max_qty = item_found['quantity']
        while True:
            try:
                qty_remove = int(input(f'Cantidad de {item_found["name"]} a eliminar (max {max_qty}): ').strip())
                if qty_remove < 1:
                    print("❌ Debes ingresar una cantidad mínima de 1.")
                    continue
                if qty_remove > max_qty:
                    print(f"❌ Cantidad máxima a eliminar es {max_qty}.")
                    continue
                break
            except ValueError:
                print("❌ Entrada inválida. Introduce un número válido.")
            except (EOFError, KeyboardInterrupt):
                print("\n ⚠️ Entrada interrumpida por el usuario.")
                return False

        # --- 4. Eliminar del carrito (Llamada al Cart) ---
        remove_cart = self._shopping_cart.remove_from_cart(product_id, qty_remove)

        if remove_cart:
            print("✅ Carrito actualizado correctamente y stock devuelto.")
            return True
        else:
            print("❌ No se pudo actualizar el carrito.")
            return False


    def checkout(self) -> bool:
        """
        Finaliza la compra: Llama al proceso de pago y muestra el resumen.
        """
        # Llamada al Cart para realizar la transacción completa
        result = self._shopping_cart.checkout()

        if result.get("success"):
            # --- Extracción de datos y Formato de Salida ---
            subtotal = result.get("subtotal", 0)
            total_paid = result.get("total_paid", 0)
            discount_applied = result.get("discount_applied", False)
            discount_percentage = int(result.get("discount", 0) * 100)
            discount_amount = result.get("discount_amount", 0)

            # Mostrar el resumen de la compra.
            print("\n" + "=" * 50)
            print(f"{' ' * 15}✅ COMPRA FINALIZADA")
            print("=" * 50)
            print(f"{'Producto':<18} | {'Qty':<5} | {'Precio Unitario':<18} | {'Monto Total':<12}")
            print("-" * 50)

            # Mostrar la lista de items comprados
            for item in result.get("items", []):
                amount = item['price'] * item['quantity']
                print(f"{item['name']:<18} | {item['quantity']:<5} | €{item['price']:<17.2f} | €{amount:<11.2f}")
            print("-" * 50)

            # Mostrar totales
            print(f"{'SUBTOTAL':<38} | €{subtotal:<11.2f}")

            if discount_applied:
                print(f"{f'DESCUENTO ({discount_percentage}%)':<38} | -€{discount_amount:<10.2f}")

            print("-" * 50)
            print(f"{'TOTAL A PAGAR':<38} | €{total_paid:<11.2f}")
            print("\n" + result.get("message", ""))
            print("=" * 50)
            return True
        else:
            print("\n❌ ERROR AL FINALIZAR COMPRA")
            print(result.get("message", "Error desconocido en el proceso de pago."))
            return False
