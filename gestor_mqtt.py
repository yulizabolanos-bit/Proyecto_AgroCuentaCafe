import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PUERTO = 1883
TOPIC_COMANDO = "agrocuenta_castillo/comando"
TOPIC_RESPUESTA = "agrocuenta_castillo/respuesta"


class GestorMQTT:
    def __init__(self, etiqueta_estado=None, ventana=None):
        self.etiqueta_estado = etiqueta_estado
        self.ventana = ventana
        self.cliente = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
        self.cliente.on_connect = self._al_conectar
        self.cliente.on_message = self._al_recibir

    def conectar(self):
        try:
            self.cliente.connect(BROKER, PUERTO, 60)
            self.cliente.loop_start()
        except Exception as e:
            print("Error conectando MQTT:", e)

    def _al_conectar(self, client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            client.subscribe(TOPIC_RESPUESTA)
            if self.etiqueta_estado and self.ventana:
                self.ventana.after(0, lambda: self.etiqueta_estado.config(text="MQTT: Conectado"))

    def _al_recibir(self, client, userdata, mensaje):
        dato = mensaje.payload.decode()
        if self.etiqueta_estado and self.ventana:
            self.ventana.after(0, lambda: self.etiqueta_estado.config(text=f"Wokwi: {dato}"))

    def enviar_orden(self, orden):
        """Envía 'GASTO', 'GANANCIA' o 'PERDIDA' hacia Wokwi"""
        self.cliente.publish(TOPIC_COMANDO, orden)

    def desconectar(self):
        self.cliente.loop_stop()
        self.cliente.disconnect()