# Importamos las clases (asumiendo que las refactorizaciones anteriores existen)
from product_poo import Product
from purchase_poo import Purchase

class Cart:
    """
    Clase para gestionar el carrito de compras, manejar ítems, calcular totales,
    aplicar descuentos y coordinar la compra final (checkout) con el stock
    y el historial de compras.
    """
    # Constantes de clase para las reglas de negocio
    DISCOUNT = 0.15
    MIN_AMOUNT = 500.00


    def __init__(self, product_manager: Product, purchase_history: Purchase):
        """
        Inicializa el carrito con una lista vacía de ítems y referencias
        a los gestores necesarios.

        Args:
            product_manager (Product): Instancia del gestor de productos.
            purchase_history (Purchase): Instancia del historial de compras.
        """
        # El estado del carrito
        self._items = []
        # Dependencias de otros gestores (Inyección de Dependencias)
        self._product_manager = product_manager
        self._purchase_history = purchase_history


    def add_to_cart(self, product_id: int, qty: int) -> bool:
        """
        Agrega cantidad de unidades del producto al carrito y actualiza el stock.

        Return: True si el producto fue agregado o actualizado, False si hay error.
        """
        if qty <= 0:
            return False

        # Usar el Product para buscar y reducir stock
        product = self._product_manager.find_product(product_id)

        if not product:
            return False

        # Reducir stock: si falla (por stock insuficiente), detenemos la operación
        if not self._product_manager.reduce_stock(product_id, qty):
            return False

        # Actualizar stock si ya esta en carrito.
        for item in self._items:
            if item["id"] == product_id:
                item["quantity"] += qty
                return True

        # Agregar al carrito si no existe
        self._items.append({
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "quantity": qty
        })
        return True


    def remove_from_cart(self, product_id: int, qty: int) -> bool:
        """
        Quita cantidad de unidades del carrito y actualiza el stock.

        Return: True si se modificó el carrito, False si el producto no estaba o qty <= 0.
        """
        if qty <= 0:
            return False

        # Iterar para encontrar el índice del ítem en el carrito
        for i, item in enumerate(self._items):
            if item["id"] == product_id:
                current_qty = item["quantity"]

                # Devolver el stock al inventario
                qty_to_return = min(qty, current_qty)
                self._product_manager.increase_stock(product_id, qty_to_return)

                if qty >= current_qty:
                    # Eliminar todo el ítem
                    self._items.pop(i)
                else:
                    # Actualizar solo la cantidad
                    item["quantity"] = current_qty - qty

                return True
        return False


    def clear_cart(self):
        """
        Vacía el carrito de compras. No actualiza el stock, ya que
        esto se maneja en remove_from_cart o en un rollback si falla el checkout.
        """
        self._items.clear()


    def get_items(self) -> list:
        """Retorna una copia de los ítems en el carrito."""
        return self._items.copy()


    def cart_subtotal(self) -> float:
        """
        Calcula el subtotal del carrito (sin descuento).
        """
        subtotal = sum(item["price"] * item["quantity"] for item in self._items)
        return round(subtotal, 2)


    def apply_discount(self, subtotal: float) -> tuple[float, float, bool]:
        """
        Calcula y aplica el descuento si el subtotal supera el monto mínimo.

        Return: (total_final, discount_amount, discount_applied)
        """
        discount_applied = subtotal >= self.MIN_AMOUNT
        reduction = 0
        total_final = subtotal

        if discount_applied:
            reduction = subtotal * self.DISCOUNT
            total_final = subtotal - reduction

        return round(total_final, 2), round(reduction, 2), discount_applied


    def checkout(self) -> dict:
        """
        Finalizar la compra: Calcula totales, persiste el stock y registra la compra.
        """
        # 1. Validación de Carrito Vacío
        if not self._items:
            return {"success": False, "message": "\nCarrito de compras vacio."}

        # 2. Re-validación y Cálculo de Totales
        subtotal = self.cart_subtotal()
        total_final, discount_amount, discount_applied = self.apply_discount(subtotal)

        # 3. Guardar el estado final del stock (maneja la persistencia de Product)
        # Nota: La reducción de stock ya ocurrió en add_to_cart, aquí solo se persiste.
        try:
            self._product_manager._save_products()
        except Exception as e:
            # Si falla al guardar el stock, necesitamos revertir los cambios de stock
            self._rollback_stock()
            return {"success": False, "message": f"Error guardando productos: {e}. Transacción revertida."}

        # 4. Generar y Registrar Historial de Compra
        items = self._items.copy()

        purchase_record = {
            "items": items,
            "subtotal": subtotal,
            "discount_applied": discount_applied,
            "discount_amount": discount_amount,
            "total": total_final
        }

        if self._purchase_history.log_purchase(purchase_record):
            message = "Compra finalizada correctamente y registrada en el historial."
        else:
            message = "Compra finalizada, pero hubo un error al registrar en el historial."

        # 5. Vaciar el carrito
        self.clear_cart()

        return {
            "success": True,
            "subtotal": subtotal,
            "total_paid": total_final,
            "items": items,
            "discount_applied": discount_applied,
            "discount": self.DISCOUNT,
            "discount_amount": discount_amount,
            "message": message
        }


    def _rollback_stock(self):
        """
        Método privado para devolver el stock al inventario si el checkout falla
        al guardar los productos.
        """
        print("\n⚠️ Iniciando Rollback de Stock...")
        for item in self._items:
            self._product_manager.increase_stock(item["id"], item["quantity"])

        # Intentar guardar el estado revertido
        try:
            self._product_manager._save_products()
            print("✅ Stock revertido y guardado exitosamente.")
        except Exception as e:
            print(f"❌ ERROR CRÍTICO: Fallo al guardar el stock revertido: {e}")
