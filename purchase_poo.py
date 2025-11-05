from pathlib import Path
import json
import datetime

class Purchase:
    """
    Clase para el manejo del historial de compras, incluyendo carga,
    guardado y registro de nuevas transacciones.
    """
    # Ruta del archivo de compras
    PURCHASES_PATH = Path("files") / "purchases.json"


    def __init__(self):
        """Inicializa el Purchase y carga el historial de compras."""
        # El historial se almacena como un atributo de instancia
        self._history = self._load_purchases()


    def _get_current_time(self):
        """
        Obtener la fecha y hora actual en formato ISO.

        Return:
            str: Cadena de texto con la fecha y hora actual.
        """
        return datetime.datetime.now().isoformat()


    def _load_purchases(self):
        """
        Cargar el historial de compras desde PURCHASES_PATH. Si no existe,
        retorna una lista vacía.
        """
        # Validar ruta.
        self.PURCHASES_PATH.parent.mkdir(exist_ok=True)

        # Crear archivo si no existe.
        if not self.PURCHASES_PATH.exists():
            return []

        # Cargar compras desde JSON.
        try:
            with self.PURCHASES_PATH.open("r", encoding="utf-8") as f:
                data = json.load(f)
                # Asegurar que data es una lista
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            print(f"\n❌ Error: El archivo '{self.PURCHASES_PATH}' contiene JSON mal formado y no se pudo cargar.")
            return []


    def _save_purchases(self):
        """
        Guarda la lista completa del historial de compras (self._history)
        en formato JSON.
        """
        # Validar ruta compras.
        self.PURCHASES_PATH.parent.mkdir(exist_ok=True)

        # Guardar las compras en el JSON.
        try:
            with self.PURCHASES_PATH.open("w", encoding="utf-8") as f:
                # Usa el atributo interno self._history
                json.dump(self._history, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Error al guardar compras en '{self.PURCHASES_PATH}': {type(e).__name__} - {e}")


    def get_history(self):
        """
        Obtener el historial de compras completo.

        Return:
            list: Una copia de la lista de diccionarios de compras.
        """
        # Retornar copia _history
        return self._history.copy()


    def log_purchase(self, purchase_data):
        """
        Registrar una nueva compra en el historial y guarda el archivo.

        Args:
            purchase_data (dict): Un diccionario con los datos de la compra a registrar.
            Debe contener todos los datos excepto el timestamp.

        Return:
            bool: True si el registro fue exitoso, False si falló.
        """
        try:
            # 1. Agregar el timestamp (si no existe)
            if "timestamp" not in purchase_data:
                purchase_data["timestamp"] = self._get_current_time()

            # 2. Añadir la nueva compra al estado interno
            self._history.append(purchase_data)

            # 3. Guardar el historial actualizado
            self._save_purchases()
            return True
        except Exception as e:
            print(f"❌ Error al registrar la compra en el historial: {e}")
            return False
