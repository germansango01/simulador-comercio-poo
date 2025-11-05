"""
🏨 Simulador de comercio online POO

Este archivo centraliza la inicialización de las clases gestoras
y ejecuta el bucle principal, utilizando la clase utils para
manejar toda la interacción.
"""
import sys
import os

# Agrega la ruta absoluta de la carpeta actual al path de búsqueda.
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# Importar las clases
from product_poo import Product
from purchase_poo import Purchase
from cart_poo import Cart
from utils_poo import utils


def main() -> None:
    """
    Inicializa las clases y controla el flujo principal del programa.
    """
    os.system('cls' if os.name == 'nt' else 'clear')
    print("🌟 Inicializando el Sistema de Comercio Online...")

    # --- Inicialización de Clases ---
    try:
        product_manager = Product()
        purchase_history = Purchase()
        shopping_cart = Cart(product_manager, purchase_history)
        ui = utils(product_manager, shopping_cart)

    except Exception as e:
        print(f"\n❌ Error fatal al inicializar el sistema: {e}")
        print("Asegúrate de que las clases Product, Purchase, Cart y utils existen.")
        return


    # --- Bucle Principal de la Aplicación ---
    while True:
        ui.show_menu()

        try:
            opcion = ui.get_option('Elije una opción: ', 1, 5)
        except (EOFError, KeyboardInterrupt):
            opcion = 5

        match opcion:
            case 1:
                ui.show_products_list()
            case 2:
                ui.add_product_to_cart()
            case 3:
                ui.remove_product_from_cart()
            case 4:
                ui.checkout()
            case 5:
                print("\n✅ Carrito de compras . ¡Hasta pronto!")
                break

        if opcion in {1, 2, 3, 4}:
            input('\nPulsa Enter para continuar...')
            os.system('cls' if os.name == 'nt' else 'clear')


if __name__ == "__main__":
    main()
