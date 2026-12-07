#!/usr/bin/env python
# coding: utf-8

# In[27]:


# Vicente Flores y Paulina Collao
# Sistemas de potencia - Programación avanzada.

import numpy as np
import matplotlib.pyplot as plt

POTENCIA_BASE_MVA = 100.0
VOLTAJE_NOMINAL_PU = 1.0 + 0j


# In[25]:


class ElementoRed:
    """Clase base para representar un elemento de la red eléctrica."""

    def __init__(self, id_equipo: str):
        """Inicializa un elemento de la red con un identificador único.
    
        Args:
            id_equipo (str): Identificador único del equipo.
        """
        self.id_equipo = id_equipo


class Generador(ElementoRed):
    """Representa un generador eléctrico en la red."""

    def __init__(
        self, 
        id_equipo: str,
        potencia: float,
        potencia_max: float,
        costo_op: float,
        nodo = None,
    ):
        """Inicializa un generador con sus propiedades específicas.

        Args:
            id_equipo (str): Identificador único del generador.
            potencia (float): Potencia actual del generador en MW.
            potencia_max (float): Potencia máxima que puede en MW.
            costo_op (float): Costo operativo unitario del generador.
        """
        super().__init__(id_equipo)
        self.__potencia = potencia
        self.__potencia_max = potencia_max
        self.__costo_op = costo_op
        self.__nodo = nodo

    def get_potencia(self):
        """Obtiene la potencia actual del generador.

        Returns:
            float: Potencia actual del generador en MW.
        """
        return self.__potencia

    def get_potencia_max(self):
        """Obtiene la potencia máxima del generador.

        Returns:
            float: Potencia máxima del generador en MW.
        """
        return self.__potencia_max

    def set_potencia(self, potencia):
        """Establece la potencia actual del generador.

        Si el valor es inválido, arroja error.

        Args:
            potencia (float): Nueva potencia del generador en MW.
        """
        if 0 <= potencia <= self.get_potencia_max():
            self.__potencia=potencia
        else:
            print(
               f"Error: La potencia {potencia} MW excede la potencia máxima {self.get_potencia_max()} MW del generador {self.id_equipo}.")


    def get_costo_op(self):
        """Obtiene el costo operativo del generador.
        
        Returns:
            float: Costo operativo del generador por unidad de energía producida.
        """
        return self.__costo_op

    def get_nodo_conectado(self):
        """Obtiene el identificador de la barra conectada.
        
        Returns:
            str | None: id de la barra o None. 
        """

        return self.__nodo


class LineaTransmision(ElementoRed):
    """Representa una línea de transmisión en la red eléctrica."""

    def __init__(
        self, 
        id_equipo: str,
        corriente: complex,
        corriente_max: float,
        impedancia: complex,
        nodo_origen = None,
        nodo_destino = None, 
        susceptancia: float = 0.0):
        """Inicializa una línea de transmisión con sus propiedades específicas.
        
        Args:
        id_equipo (str): Identificador único de la línea de transmisión.
        corriente (float): Corriente actual que fluye por la línea en amperios.
        corriente_max (float): Corriente máxima que puede soportar la línea en amperios.
        impedancia (float): Impedancia de la línea en ohmios.
        """

        super().__init__(id_equipo)
        self.__corriente = corriente
        self.__corriente_max = corriente_max
        self.__impedancia = impedancia
        self.__nodo_origen = nodo_origen
        self.__nodo_destino = nodo_destino
        self.__susceptancia = susceptancia

    def get_corriente(self):
        """Obtiene la corriente actual de la línea de transmisión.
        
        Returns:
            float: Corriente actual de la línea en p.u.
        """
        return self.__corriente
    
    def get_corriente_max(self):
        """Obtiene la corriente máxima que puede soportar la línea.
        
        Returns:
            float: Corriente máxima de la línea en amperios.
        """
        return self.__corriente_max

    def get_nodo_origen(self):
        """Obtiene el identificador de la barra de origen.
        
        Returns: 
            str | None: Identificador de la barra o None.
        """
        return self.__nodo_origen

    def get_nodo_destino(self):
        """Obtiene el identificador de la barra de destino.
        
        Returns: 
            str | None: Identificador de la barra o None.
        """
        return self.__nodo_destino

    def get_impedancia(self):
        """Obtiene la impedancia compleja de la línea.
        
        Returns:
            complex: Impedancia de la línea en p.u.
        """
        return self.__impedancia

    def get_susceptancia(self):
        """Obtiene la susceptancia transversal total.
        
        Returns:
            float: Susceptancia en p.u.
        """
        return self.__susceptancia


class Carga(ElementoRed):
    """Representa una carga eléctrica en la red."""

    def __init__(
        self, 
        id_equipo: str, 
        demanda: float, 
        nodo=None):

        """Inicializa una carga eléctrica.

        Args:
            id_equipo (str): Identificador único de la carga.
            demanda (float): Demanda activa en MW.
            nodo (str | None): Identificador de la barra, si se conoce.

        Returns:
            None.
        """
        super().__init__(id_equipo)
        self.__demanda = demanda
        self.__nodo = nodo

    def get_demanda(self):
        """Obtiene la demanda de la carga.
        
        Returns:
            float: Demanda de la carga en MW.
        """
        return self.__demanda

    def get_nodo(self):
        """Obtiene el identificador de la barra conectada.
        
        Returns:
            str | None: Identificador de la barra o None.
        """
        return self.__nodo


# In[ ]:


class Nodo(ElementoRed):
    """Representa una barra del sistema de potencia."""

    def __init__(
        self, 
        id_barra: str, 
        voltaje: complex = VOLTAJE_NOMINAL_PU,
        slack: bool = False
    ):
        """Inicializa una barra del sistema.

        Args:
            id_barra (str): Identificador único de la barra.
            voltaje (complex): Fasor de voltaje en p.u.
            slack (bool): Indica si es la barra de referencia.

        Returns:
            None.
        """
        super().__init__(id_barra)
        self.__voltaje = voltaje
        self.__slack = slack

    # Actualizamos atributos de la clase Nodo para incluir el voltaje y el tipo de barra (slack o no slack).
    def get_voltaje(self):
        """Obtiene el voltaje de la barra.
        
        Returns:
            complex: Voltaje de la barra en forma compleja (magnitud y ángulo).
        """
        return self.__voltaje

    def es_slack(self):
        """Indica si la barra es de tipo slack.
        
        Returns:
            bool: True si la barra es slack, False en caso contrario.
        """
        return self.__slack

    def set_voltaje(self, voltaje):
        """Establece el voltaje de la barra.
        
        Args:
            voltaje: Nuevo voltaje de la barra (magnitud y ángulo).
        """
        self.__voltaje = voltaje


# In[ ]:


# Clase gestora
class SistemaPotencia:
    """Gestiona los elementos de la red eléctrica y realiza cálculos agregados."""
    def __init__(self):
        """Inicializa el diccionario de elementos.

        Returns:
            None.
        """
        self.elementos={}

    def agregar_elemento(self, elemento):
        """Agrega un elemento a la colección de elementos del sistema por id.
        
        Args:
            elemento (ElementoRed): Instancia de un elemento de la red 
            (Generador, LineaTransmision, Carga).
        """
        self.elementos[elemento.id_equipo] = elemento

    def buscar_elemento_por_id(self, id_equipo: str):
        """Busca un elemento en la colección por su identificador único.
        
        Args:
            id_equipo (str): Identificador único del equipo a buscar.
        
        Returns:
            ElementoRed: El elemento encontrado o None si no se encuentra.
        """
        return self.elementos.get(id_equipo, None)

    def _calcular_total(self, tipo_clase, metodo_getter):# evita DRY - Don't Repeat Yourself
        """Método auxiliar genérico para sumar valores según el tipo de elemento.
        
        Args:
            tipo_clase (type): Tipo de clase de los elementos a considerar 
            (Generador, Carga, LineaTransmision).
            metodo_getter (str): Nombre del método getter que se utilizará
            para obtener el valor a sumar.
        
        Returns:
            float | complex: Suma total de los valores obtenidos de los 
            elementos del tipo especificado.
        """
        total = 0
        for elemento in self.elementos.values():
            if isinstance(elemento, tipo_clase):
            #getattr para llamar dinámicamente al método getter (ej: 'get_demanda')
                total += getattr(elemento, metodo_getter)()
        return total
    
    def calcular_costo_total(self):
        """Calcula el costo operativo total de todos los generadores en el 
        sistema.
        
        Returns:
            float: Costo operativo total en $/h.
        """
        return sum(
            generador.get_potencia() * generador.get_costo_op()
            for generador in self.get_generadores()
        )

    def calcular_demanda_total(self):
        """Calcula la demanda total de todas las cargas en el sistema.
        
        Returns:
            float: Demanda total de todas las cargas en MW.
        """
        return self._calcular_total(Carga, "get_demanda")

    def calcular_corriente_total(self):
        """Calcula la corriente total que fluye por todas las líneas de
        transmisión en el sistema.
        
        Returns:
            float: Corriente total de todas las líneas en amperios.
        """
        return self._calcular_total(LineaTransmision, "get_corriente")

    #Para obtener una lista de un elemento específico del sistema
    def _obtener_elementos(self, tipo_clase):
        """Obtiene los elementos de un tipo específico.
        
        Args:
            tipo_clase (type): Clase que se desea seleccionar.

        Returns:
            list: Lista de objetos de la clase indicada.
        """
        return [
            elemento for elemento in self.elementos.values()
            if isinstance(elemento, tipo_clase)
        ]

    def get_nodos(self):
        """Obtiene los nodos del sistema.
        
        Returns:
            list[Nodo]: Objetos de la clase Nodo.
        """
        return self._obtener_elementos(Nodo)

    def get_generadores(self):
        """Obtiene los generadores del sistema.
        
        Returns:
            list[Generador]: Objetos de la clase Generador.
        """
        return self._obtener_elementos(Generador)

    def get_cargas(self):
        """Obtiene las cargas del sistema.
        
        Returns:
            list[Carga]: Objetos de la clase Carga.
        """
        return self._obtener_elementos(Carga)

    def get_lineas(self):
        """Obtiene las líneas del sistema.
        
        Returns:
            list[LineaTransmision]: Objetos de la clase LineaTransmision.
        """
        return self._obtener_elementos(LineaTransmision)


# In[5]:


g1 = Generador(
    id_equipo="G1",
    potencia=100,
    potencia_max=150,
    costo_op=25
)

c1 = Carga(
    id_equipo="C1",
    demanda=80)


# In[6]:


print(g1.get_potencia()) 
print(g1.get_costo_op())
print(c1.get_demanda())


# Hito 2

# 1) Ordenamiento

# In[ ]:


def merge_sort_generadores(generadores):
    """Ordena los generadores de menor a mayor costo operativo.
    
    Args:
        generadores (list[Generador]): Unidades por ordenar.

    Returns:
        list[Generador]: Generadores ordenados por costo.
    """

    #Una lista vacía o con un solo generador ya está ordenada.
    if len(generadores) <= 1:
        return generadores

    #Dividir la lista y ordenar cada mitad.
    medio = len(generadores) // 2
    izquierda = merge_sort_generadores(generadores[:medio])
    derecha = merge_sort_generadores(generadores[medio:])

    #Fusionar las dos mitades ordenadas.
    ordenados = []
    i = 0
    j = 0

    while i < len(izquierda) and j < len(derecha):
        if izquierda[i].get_costo_op() <= derecha[j].get_costo_op():
            ordenados.append(izquierda[i])
            i += 1
        else:
            ordenados.append(derecha[j])
            j += 1

    #Cuando se acaba una mitad, agregar lo que queda de la otra.
    while i < len(izquierda):
        ordenados.append(izquierda[i])
        i += 1

    while j < len(derecha):
        ordenados.append(derecha[j])
        j += 1

    return ordenados


# In[8]:


g1 = Generador(
    id_equipo="G1",
    potencia=0,
    potencia_max=60,
    costo_op=35
)

g2 = Generador(
    id_equipo="G2",
    potencia=0,
    potencia_max=50,
    costo_op=20
)

g3 = Generador(
    id_equipo="G3",
    potencia=0,
    potencia_max=40,
    costo_op=28
)

generadores = [g1, g2, g3]
ordenados = merge_sort_generadores(generadores)

for generador in ordenados:
    print(generador.id_equipo, generador.get_costo_op())


# 2) Despacho económico uninodal

# In[31]:


def despacho_economico(generadores, demanda):
    """Devuelve la potencia despachada por cada generador, en MW.
    
    Actualiza la potencia de los generadores. No considera
    pérdidas ni límites de transmisión.

    Args:
        generadores (list[Generador]): Unidades disponibles.
        demanda (float): Demanda activa en MW.

    Returns:
        dict[str, float]: Potencia asignada en MW por generador.
    """

    #Del más barato al más caro
    ordenados = merge_sort_generadores(generadores)

    #Al inicio, toda la demanda está pendiente.
    demanda_pendiente = demanda
    despacho = {}

    for generador in ordenados:
        #Asignar solo lo que falta cubrir, respetando el máximo del generador.
        potencia_asignada = min(generador.get_potencia_max(), demanda_pendiente)

        #Actualizar el generador y guardar sus MW en el diccionario.
        generador.set_potencia(potencia_asignada)
        despacho[generador.id_equipo] = potencia_asignada

        #Descontar los MW que ya se asignaron.
        demanda_pendiente -= potencia_asignada

    return despacho


# In[ ]:


# Definir la carga y obtener la demanda en MW.
c1 = Carga(
    id_equipo="C1",
    demanda=80
)
demanda = c1.get_demanda()


# In[ ]:


# Calcular cuántos MW debe entregar cada generador.
potencia_a_despachar = despacho_economico(generadores, demanda)

# Mostrar el despacho en el orden en que se asignó la potencia.
for id_generador, potencia in potencia_a_despachar.items():
    print(f"{id_generador}: {potencia} MW")

# Calcular el costo total: potencia [MW] por costo unitario [$/MWh].
costo_total = 0
for generador in generadores:
    costo_total += generador.get_potencia() * generador.get_costo_op()

potencia_total = sum(potencia_a_despachar.values())

print(f"Potencia total despachada: {potencia_total} MW")
print(f"Demanda sin atender: {demanda - potencia_total} MW")
print(f"Costo total: {costo_total} $/h")


# 3) Tablas Hash

# In[32]:


sistema = SistemaPotencia()

# Registrar dos barras con identificadores únicos.
sistema.agregar_elemento(Nodo("Barra_Quillota"))
sistema.agregar_elemento(Nodo("Barra_Centro"))

# Buscar una barra por su id y mostrar el nombre del objeto recuperado.
barra = sistema.buscar_elemento_por_id("Barra_Quillota")
print(barra.id_equipo)  # Barra_Quillota


# Hito 3

# Modelamiento matricial

# In[ ]:


import numpy as np

def construir_ybus(nodos, lineas):
    """Construye la matriz de admitancia nodal (Ybus) del sistema de potencia.
    
    Args:
        nodos (list): Lista de instancias de la clase Nodo.
        lineas (list): Lista de instancias de la clase LineaTransmision.
    
    Returns:
        np.ndarray: Matriz Ybus representada como un arreglo de NumPy
        (matriz cuadrada).
    """

    n = len(nodos)
    # Se crea un diccionario para relacionar indices con posiciones de matriz
    indices = {
        nodo.id_equipo: i
        for i, nodo in enumerate(nodos)}

    # Se inicializa matriz de dimensiones n x n, con ceros
    Ybus = np.zeros((n, n), dtype=complex)

    # Obtener los indices de origen y destino de las lineas
    origen = np.array([
        indices[linea.get_nodo_origen()]
        for linea in lineas
    ], dtype=int)

    destino = np.array([
        indices[linea.get_nodo_destino()]
        for linea in lineas
    ], dtype=int)

    # Obtener el vector de impedancias
    impedancias = np.array([
        linea.get_impedancia()
        for linea in lineas
    ], dtype=complex)

    # Obtener las susceptancias transversales.
    susceptancias = np.array([
        linea.get_susceptancia()
        for linea in lineas
    ], dtype=float)

    # Calcular las admitancias shunt de cada extremo.
    admitancias_shunt = 1j * susceptancias / 2

    # Calcular todas las admitancias de forma vectorizada
    admitancias = 1 / impedancias

    #Ahora se agregan los elementos calculados dentro de la matriz

    # Elementos diagonales.
    np.add.at(
        Ybus, (origen, origen),
        admitancias + admitancias_shunt
    )

    np.add.at(
        Ybus, (destino, destino),
        admitancias + admitancias_shunt
)

    # Elementos fuera de la diagonal.
    np.add.at(Ybus, (origen, destino), -admitancias)
    np.add.at(Ybus, (destino, origen), -admitancias)

    return Ybus


# Resolución sin bucles

# In[ ]:


def resolver_voltajes(Ybus, I, nodos):
    """Resuelve los voltajes nodales considerando una
    barra Slack mediante algebra matricial vectorizada.
    
    Args:
        ybus (np.ndarray): Matriz de admitancia nodal en p.u.
        I (np.ndarray): Corrientes nodales estimadas en p.u.
        nodos (list[Nodo]): Barras en el orden de la matriz.

    Returns:
        np.ndarray: Fasores de voltaje en p.u.
    """

    # Identificar automaticamente la barra Slack.
    referencias = np.array([
        nodo.es_slack()
        for nodo in nodos
    ], dtype=bool)

    indices_slack = np.flatnonzero(referencias)

    if len(indices_slack) != 1:
        raise ValueError(
            "Debe existir exactamente una barra Slack."
        )

    indice_slack = indices_slack[0]

    # Obtener el voltaje conocido de la Slack.
    v_slack = nodos[indice_slack].get_voltaje()

    # Copiar los arreglos originales.
    Y = Ybus.copy()
    i_mod = np.array(I, dtype=complex, copy=True)

    # Imponer el voltaje de la barra Slack.
    Y[indice_slack, :] = 0
    Y[indice_slack, indice_slack] = 1
    i_mod[indice_slack] = v_slack

    # Resolver el sistema sin bucles matriciales.
    V = np.linalg.solve(Y, i_mod)

    return V


# In[36]:


def construir_vector_corrientes(
    nodos: list[Nodo], 
    generadores: list[Generador],
    cargas: list[Carga],
    s_base: float = POTENCIA_BASE_MVA
) -> np.ndarray:
    """Construye el vector de corrientes nodales en p.u.

    Considera tension nominal de 1 p.u. y factor de
    potencia unitario.

    Args:
        nodos (list[Nodo]): Barras en el orden de la matriz.
        generadores (list[Generador]): Generadores despachados.
        cargas (list[Carga]): Cargas conectadas a las barras.
        s_base (float): Potencia base en MVA.

    Returns:
        np.ndarray: Vector complejo de corrientes estimadas en p.u.
    """

    # Relacionar barras con posiciones del vector.
    indices = {
        nodo.id_equipo: i
        for i, nodo in enumerate(nodos)
    }

    # Inicializar vector de potencias netas.
    S = np.zeros(len(nodos), dtype=complex)

    # Obtener barras de los generadores.
    indices_gen = np.array([
        indices[g.get_nodo_conectado()]
        for g in generadores
    ], dtype=int)

    # Obtener potencias despachadas en p.u.
    potencias_gen = np.array([
        g.get_potencia()
        for g in generadores
    ]) / s_base

    # Obtener barras de las cargas.
    indices_carga = np.array([
        indices[c.get_nodo()]
        for c in cargas
    ], dtype=int)

    # Obtener demandas en p.u.
    potencias_carga = np.array([
        c.get_demanda()
        for c in cargas
    ]) / s_base

    # Acumular generacion y demanda.
    np.add.at(S, indices_gen, potencias_gen)
    np.add.at(S, indices_carga, -potencias_carga)

    # Calcular corrientes a partir del voltaje nominal.
    V_nominal = 1.0 + 0j
    I = np.conj(S / V_nominal)

    return I


# Crear un Sistema Eléctrico

# In[37]:


# Crear sistema de potencia
sistema = SistemaPotencia()

# Barras
b1 = Nodo("B1", voltaje=1.0 + 0j, slack=True)
b2 = Nodo("B2")
b3 = Nodo("B3")

# Generadores
g1 = Generador("G1", 0, 100, 30, "B1")
g2 = Generador("G2", 0, 80, 20, "B2")

# Cargas
c1 = Carga("C1", 40, "B2")
c2 = Carga("C2", 60, "B3")

# Líneas de transmisión
l12 = LineaTransmision(
    "L12", 0, 1.5, 0.02 + 0.10j,
    "B1", "B2", 0.02
)

l13 = LineaTransmision(
    "L13", 0, 1.5, 0.04 + 0.20j,
    "B1", "B3", 0.01
)

l23 = LineaTransmision(
    "L23", 0, 1.5, 0.03 + 0.15j,
    "B2", "B3", 0.02
)

# Registrar todos los elementos
for elemento in [b1, b2, b3, g1, g2, c1, c2,
                 l12, l13, l23]:
    sistema.agregar_elemento(elemento)


# In[38]:


nodos = sistema.get_nodos()
generadores = sistema.get_generadores()
cargas = sistema.get_cargas()
lineas = sistema.get_lineas()

print("Cantidad de barras:", len(nodos))
print("Cantidad de generadores:", len(generadores))
print("Cantidad de cargas:", len(cargas))
print("Cantidad de líneas:", len(lineas))


# Ejecutar el despacho económico

# In[39]:


demanda = sistema.calcular_demanda_total()

despacho = despacho_economico(generadores, demanda)

print("Demanda total:", demanda, "MW")
print("Despacho:", despacho)
print("Costo total:", sistema.calcular_costo_total(), "$/h")


# Matriz Y_bus

# In[40]:


Ybus = construir_ybus(nodos, lineas)

print("Matriz de admitancia nodal:")
print(np.round(Ybus, 4))


# In[41]:


I = construir_vector_corrientes(
    nodos, generadores, cargas
)

print("Corrientes inyectadas [p.u.]:")
print(I)


# In[42]:


V = resolver_voltajes(Ybus, I, nodos)

print("Voltajes complejos [p.u.]:")
print(np.round(V, 4))

print("Magnitudes [p.u.]:")
print(np.round(np.abs(V), 4))

print("Ángulos [grados]:")
print(np.round(np.angle(V, deg=True), 4))


# Gráfico de voltajes obtenidos

# In[43]:


def graficar_voltajes(nodos, V):
    """Grafica y exporta el perfil de voltajes nodales."""

    barras = [nodo.id_equipo for nodo in nodos]
    magnitudes = np.abs(V)

    fig, ax = plt.subplots(figsize=(7, 4))

    #Perfil de voltajes.
    ax.plot(
        barras, magnitudes,
        color="navy",
        marker="o",
        linewidth=1.8,
        label="Voltaje nodal"
    )

    #Voltaje nominal de referencia.
    ax.axhline(
        y=1.0,
        color="gray",
        linestyle="--",
        label="Voltaje nominal"
    )

    # Rotulación de ejes.
    ax.set_xlabel("Barra del sistema")
    ax.set_ylabel("Magnitud de voltaje [p.u.]")

    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()

    # Caption inferior.
    fig.text(
        0.5, 0.02,
        "Fig. 1. Perfil de voltajes nodales del sistema de potencia.",
        ha="center",
        fontsize=9
    )

    fig.tight_layout(rect=[0, 0.08, 1, 1])

    # Exportar gráfico.
    fig.savefig("perfil_voltajes.pdf", bbox_inches="tight")
    fig.savefig("perfil_voltajes.png", dpi=300,
                bbox_inches="tight")

    plt.show()


# In[23]:


graficar_voltajes(nodos, V)

