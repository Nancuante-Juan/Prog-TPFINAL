import sqlite3
from datetime import datetime

class HerramientasDB:
    def __init__(self, db_name="herramientas_informatica.db"):
        self.db_name = db_name
        self.init_db()
    def init_db(self):
            """Inicializa la base de datos y crea la tabla si no existe"""
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
        
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS herramientas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    marca TEXT,
                    modelo TEXT,
                    precio REAL,
                    cantidad INTEGER DEFAULT 1,
                    descripcion TEXT,
                    fecha_adquisicion DATE,
                    estado TEXT CHECK(estado IN ('Disponible', 'En uso', 'Mantenimiento', 'Dañado'))
                )
            ''')
        
            conn.commit()
            conn.close()
            print("Base de datos inicializada correctamente")


    def crear_herramienta(self, nombre, categoria, marca=None, modelo=None,
                            precio=None, cantidad=1, descripcion=None, estado='Disponible'):
            
            try:
                conn = sqlite3.connect(self.db_name)
                cursor = conn.cursor()
            
                cursor.execute('''
                    INSERT INTO herramientas
                    (nombre, categoria, marca, modelo, precio, cantidad, descripcion, fecha_adquisicion, estado)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (nombre, categoria, marca, modelo, precio, cantidad, descripcion, datetime.now().date(), estado))
            
                conn.commit()
                herramienta_id = cursor.lastrowid
                conn.close()
            
                print(f"Herramienta '{nombre}' creada con ID: {herramienta_id}")
                return herramienta_id
            
            except sqlite3.Error as e:
                print(f"Error al crear herramienta: {e}")
                return None
            
    def leer_herramientas(self, filtro=None, valor=None):       
            try:
                conn = sqlite3.connect(self.db_name)
                cursor = conn.cursor()
            
                if filtro and valor:
                    cursor.execute(f'''
                        SELECT * FROM herramientas WHERE {filtro} LIKE ?
                    ''', (f'%{valor}%',))
                else:
                    cursor.execute('SELECT * FROM herramientas')
            
                herramientas = cursor.fetchall()
                conn.close()
            
                return herramientas
            
            except sqlite3.Error as e:
                print(f"Error al leer herramientas: {e}")
                return []
            
    def actualizar_herramienta(self, herramienta_id, **kwargs):        
            try:
                if not kwargs:
                    print("No se proporcionaron campos para actualizar")
                    return False
                
                conn = sqlite3.connect(self.db_name)
                cursor = conn.cursor()
            
                # Construir la consulta dinámicamente
                set_clause = ', '.join([f"{key} = ?" for key in kwargs.keys()])
                valores = list(kwargs.values())
                valores.append(herramienta_id)
            
                cursor.execute(f'''
                    UPDATE herramientas
                    SET {set_clause}
                    WHERE id = ?
                ''', valores)
            
                conn.commit()
                filas_afectadas = cursor.rowcount
                conn.close()
            
                if filas_afectadas > 0:
                    print(f"Herramienta ID {herramienta_id} actualizada correctamente")
                    return True
                else:
                    print(f"No se encontró la herramienta con ID {herramienta_id}")
                    return False
                
            except sqlite3.Error as e:
                print(f"Error al actualizar herramienta: {e}")
                return False

    def eliminar_herramienta(self, herramienta_id):        
            try:
                conn = sqlite3.connect(self.db_name)
                cursor = conn.cursor()
            
                cursor.execute('DELETE FROM herramientas WHERE id = ?', (herramienta_id,))
            
                conn.commit()
                filas_afectadas = cursor.rowcount
                conn.close()
            
                if filas_afectadas > 0:
                    print(f"Herramienta ID {herramienta_id} eliminada correctamente")
                    return True
                else:
                    print(f"No se encontró la herramienta con ID {herramienta_id}")
                    return False
                
            except sqlite3.Error as e:
                print(f"Error al eliminar herramienta: {e}")
                return False

    def mostrar_herramientas(self, herramientas=None):        
            if herramientas is None:
                herramientas = self.leer_herramientas()
            
            if not herramientas:
                print("No hay herramientas en la base de datos")
                return
            
            print("\n" + "="*100)
            print(f"{'ID':<3} {'Nombre':<20} {'Categoría':<15} {'Marca':<12} {'Modelo':<15} {'Precio':<8} {'Cant':<4} {'Estado':<12}")
            print("-"*100)
        
            for herramienta in herramientas:
                print(f"{herramienta[0]:<3} {herramienta[1]:<20} {herramienta[2]:<15} {herramienta[3] or 'N/A':<12} "
                    f"{herramienta[4] or 'N/A':<15} ${herramienta[5] or 0:<7} {herramienta[6]:<4} {herramienta[8]:<12}")

    def buscar_herramientas(self, criterio, valor):        
            criterios_validos = ['nombre', 'categoria', 'marca', 'modelo', 'estado']
        
            if criterio not in criterios_validos:
                print(f"Criterio no válido. Use uno de: {', '.join(criterios_validos)}")
                return []
            
            herramientas = self.leer_herramientas(criterio, valor)
        
            if herramientas:
                print(f"\nResultados de búsqueda para {criterio}='{valor}':")
                self.mostrar_herramientas(herramientas)
            else:
                print(f"No se encontraron herramientas con {criterio}='{valor}'")
            
            return herramientas

    def generar_reporte_inventario(self):        
            try:
                conn = sqlite3.connect(self.db_name)
                cursor = conn.cursor()
            
                # Total de herramientas
                cursor.execute('SELECT COUNT(*), SUM(cantidad) FROM herramientas')
                total_herramientas, total_unidades = cursor.fetchone()
            
                # Herramientas por categoría
                cursor.execute('''
                    SELECT categoria, COUNT(*), SUM(cantidad)
                    FROM herramientas
                    GROUP BY categoria
                ''')
                por_categoria = cursor.fetchall()
            
                # Herramientas por estado
                cursor.execute('''
                    SELECT estado, COUNT(*), SUM(cantidad)
                    FROM herramientas
                    GROUP BY estado
                ''')
                por_estado = cursor.fetchall()
            
                conn.close()
            
                print("\n" + "="*50)
                print("REPORTE DE INVENTARIO")
                print("="*50)
                print(f"Total de tipos de herramientas: {total_herramientas}")
                print(f"Total de unidades: {total_unidades or 0}")
            
                print("\nPor categoría:")
                for categoria, count, unidades in por_categoria:
                    print(f"  {categoria}: {count} tipos, {unidades} unidades")
                
                print("\nPor estado:")
                for estado, count, unidades in por_estado:
                    print(f"  {estado}: {count} tipos, {unidades} unidades")
                
            except sqlite3.Error as e:
                print(f"Error al generar reporte: {e}")

def main():
    db = HerramientasDB()
   
    while True:
        print("\n" + "="*50)
        print("SISTEMA DE GESTIÓN DE HERRAMIENTAS INFORMÁTICAS")
        print("="*50)
        print("1. Agregar nueva herramienta")
        print("2. Ver todas las herramientas")
        print("3. Buscar herramienta")
        print("4. Actualizar herramienta")
        print("5. Eliminar herramienta")
        print("6. Reporte de inventario")
        print("7. Salir")
       
        opcion = input("\nSeleccione una opción: ")
       
        if opcion == "1":
            print("\nAgregar nueva herramienta:")
            nombre = input("Nombre: ")
            categoria = input("Categoría: ")
            marca = input("Marca: ") or None
            modelo = input("Modelo: ") or None
            precio = input("Precio (opcional): ")
            cantidad = input("Cantidad (default 1): ")
            descripcion = input("Descripción (opcional): ") or None
            estado = input("Estado (Disponible/En uso/Mantenimiento/Dañado): ") or "Disponible"
           
            precio = float(precio) if precio else None
            cantidad = int(cantidad) if cantidad else 1
           
            db.crear_herramienta(nombre, categoria, marca, modelo, precio, cantidad, descripcion, estado)
           
        elif opcion == "2":
            herramientas = db.leer_herramientas()
            db.mostrar_herramientas(herramientas)
           
        elif opcion == "3":
            print("\nBuscar por:")
            print("1. Nombre")
            print("2. Categoría")
            print("3. Marca")
            print("4. Estado")
            sub_opcion = input("Seleccione: ")
           
            criterios = {'1': 'nombre', '2': 'categoria', '3': 'marca', '4': 'estado'}
            if sub_opcion in criterios:
                valor = input(f"Ingrese {criterios[sub_opcion]}: ")
                db.buscar_herramientas(criterios[sub_opcion], valor)
            else:
                print("Opción no válida")
               
        elif opcion == "4":
            herramienta_id = input("ID de la herramienta a actualizar: ")
            if herramienta_id.isdigit():
                print("Deje en blanco los campos que no desea cambiar:")
                campos = {}
                if nombre := input("Nuevo nombre: "): campos['nombre'] = nombre
                if categoria := input("Nueva categoría: "): campos['categoria'] = categoria
                if marca := input("Nueva marca: "): campos['marca'] = marca
                if modelo := input("Nuevo modelo: "): campos['modelo'] = modelo
                if precio := input("Nuevo precio: "): campos['precio'] = float(precio)
                if cantidad := input("Nueva cantidad: "): campos['cantidad'] = int(cantidad)
                if descripcion := input("Nueva descripción: "): campos['descripcion'] = descripcion
                if estado := input("Nuevo estado: "): campos['estado'] = estado
               
                if campos:
                    db.actualizar_herramienta(int(herramienta_id), **campos)
                else:
                    print("No se proporcionaron campos para actualizar")
            else:
                print("ID debe ser un número")
               
        elif opcion == "5":
            herramienta_id = input("ID de la herramienta a eliminar: ")
            if herramienta_id.isdigit():
                confirmar = input("¿Está seguro? (s/n): ")
                if confirmar.lower() == 's':
                    db.eliminar_herramienta(int(herramienta_id))
            else:
                print("ID debe ser un número")
               
        elif opcion == "6":
            db.generar_reporte_inventario()
           
        elif opcion == "7":
            print("¡Hasta luego!")
            break
           
        else:
            print("Opción no válida")

if __name__ == "__main__":
    main()