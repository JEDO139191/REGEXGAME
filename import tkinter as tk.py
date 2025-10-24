import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import re

# === Lista de ejercicios (actualizada) ===
ejercicios = [
    {"descripcion": "1. Coincide una palabra que comience con mayúscula y tenga al menos 3 letras.",
     "solucion": r"[A-Z][a-z]{2,}", "ejemplos_validos": ["Hola", "Mundo"], "ejemplos_invalidos": ["ho", "hola", "m", "AA"]},
    {"descripcion": "2. Coincide una cadena que contenga exactamente 4 dígitos seguidos.",
     "solucion": r"\d{4}", "ejemplos_validos": ["2025", "1234"], "ejemplos_invalidos": ["123", "20251", "abcd"]},
    {"descripcion": "3. Coincide una palabra que empiece con 'a' o 'A' y termine en 'z'.",
     "solucion": r"[Aa]\w*z", "ejemplos_validos": ["avanz", "Alcatraz"], "ejemplos_invalidos": ["azul", "zaza", "abc"]},
    {"descripcion": "4. Coincide un número entero positivo o negativo.",
     "solucion": r"-?\d+", "ejemplos_validos": ["42", "-13"], "ejemplos_invalidos": ["--5", "abc", "12.5"]},
    {"descripcion": "5. Coincide una palabra que contenga al menos un número.",
     "solucion": r"\w*\d\w*", "ejemplos_validos": ["abc1", "x2025y"], "ejemplos_invalidos": ["hola", "regex"]},
    {"descripcion": "6. Coincide una palabra que empiece con 'p' y termine con 'a'.",
     "solucion": r"p.*a",
     "ejemplos_validos": ["panda", "palabra", "pera"],
     "ejemplos_invalidos": ["Papa", "pizzaa"]},
    {"descripcion": "7. Coincide una cadena que contenga al menos un espacio.",
     "solucion": r"\s+", "ejemplos_validos": ["hola mundo", "mi nombre es Ana"], "ejemplos_invalidos": ["hola", "mundo"]},
    {"descripcion": "8. Coincide una palabra que termine con 'ing'.",
     "solucion": r"\w+ing\b", "ejemplos_validos": ["running", "coding", "playing"], "ejemplos_invalidos": ["run", "runner", "ings"]},
    {"descripcion": "9. Coincide una palabra que contenga solo letras mayúsculas (mínimo 2).",
     "solucion": r"^[A-Z]{2,}$", "ejemplos_validos": ["USA", "HTML", "OK"], "ejemplos_invalidos": ["usa", "UsA", "U"]},
    {"descripcion": "10. Coincide una cadena que empiece con una letra y termine con un número.",
     "solucion": r"^[A-Za-z].*\d$", "ejemplos_validos": ["abc3", "Hola9"], "ejemplos_invalidos": ["3Hola", "Hola", "123"]}
]


# === Pantalla de menú principal ===
class MenuPrincipal(tk.Frame):
    def __init__(self, root, iniciar_callback):
        super().__init__(root, bg="#f9f9f9")
        self.root = root
        self.iniciar_callback = iniciar_callback
        self.pack(fill="both", expand=True)

        tk.Label(self, text="🧠 Práctica de Expresiones Regulares",
                 font=("Arial", 22, "bold"), bg="#f9f9f9", fg="#333").pack(pady=40)

        tk.Label(self,
                 text=("Selecciona un modo de práctica.\n"
                       "Completa los 10 ejercicios en orden y observa tu progreso."),
                 font=("Arial", 13), bg="#f9f9f9", fg="#555", justify="center").pack(pady=10)

        tk.Button(self, text="⏱️ Modo contrarreloj (60s por ejercicio)",
                  command=lambda: self.iniciar_callback("contrarreloj"),
                  bg="#E53935", fg="white", font=("Arial", 13, "bold"),
                  width=30, height=2, relief="flat").pack(pady=15)

        tk.Button(self, text="🌿 Modo libre (sin límite de tiempo)",
                  command=lambda: self.iniciar_callback("libre"),
                  bg="#43A047", fg="white", font=("Arial", 13, "bold"),
                  width=30, height=2, relief="flat").pack(pady=5)

        tk.Label(self, text="Desarrollado con ❤️ y Tkinter",
                 font=("Arial", 10), bg="#f9f9f9", fg="#999").pack(side="bottom", pady=15)


# === Pantalla de resumen final ===
class ResumenFinal(tk.Frame):
    def __init__(self, root, volver_callback, aciertos, errores):
        super().__init__(root, bg="#f9f9f9")
        self.root = root
        self.volver_callback = volver_callback
        self.pack(fill="both", expand=True)

        total = aciertos + errores
        porcentaje = (aciertos / total * 100) if total > 0 else 0

        tk.Label(self, text="📊 Resumen de tu práctica",
                 font=("Arial", 22, "bold"), bg="#f9f9f9", fg="#333").pack(pady=30)

        resumen = f"✅ Aciertos: {aciertos}\n❌ Errores: {errores}\n📈 Precisión: {porcentaje:.2f}%"
        tk.Label(self, text=resumen, font=("Arial", 16),
                 bg="#f9f9f9", fg="#333", justify="center").pack(pady=20)

        tk.Button(self, text="🏠 Volver al menú principal",
                  command=self.volver_callback,
                  bg="#2196F3", fg="white", font=("Arial", 13, "bold"),
                  width=25, height=2, relief="flat").pack(pady=10)

        tk.Button(self, text="🚪 Salir",
                  command=self.root.destroy,
                  bg="#E53935", fg="white", font=("Arial", 13, "bold"),
                  width=25, height=2, relief="flat").pack(pady=10)


# === Pantalla de práctica ===
class RegexTrainerApp(tk.Frame):
    def __init__(self, root, finalizar_callback, volver_callback, modo):
        super().__init__(root, bg="#f9f9f9")
        self.root = root
        self.finalizar_callback = finalizar_callback
        self.volver_callback = volver_callback
        self.modo = modo
        self.pack(fill="both", expand=True)

        self.indice = 0
        self.aciertos = 0
        self.errores = 0
        self.total = len(ejercicios)
        self.tiempo_restante = 60
        self.temporizador_activo = False

        style = ttk.Style()
        style.configure("Custom.Horizontal.TProgressbar", troughcolor="#e0e0e0",
                        background="#90CAF9", thickness=20)

        tk.Label(self, text="🎯 Práctica de Expresiones Regulares",
                 font=("Arial", 18, "bold"), bg="#f9f9f9", fg="#333").pack(pady=10)

        header_frame = tk.Frame(self, bg="#f9f9f9")
        header_frame.pack(pady=5)

        self.progreso_label = tk.Label(header_frame, text="Progreso: 0 / 10 (0%)",
                                       font=("Arial", 12, "bold"), bg="#f9f9f9", fg="#555")
        self.progreso_label.pack(side="left", padx=10)

        self.score_label = tk.Label(header_frame, text="✅ Aciertos: 0   ❌ Errores: 0",
                                    font=("Arial", 12, "bold"), bg="#f9f9f9", fg="#333")
        self.score_label.pack(side="right", padx=10)

        self.progress = ttk.Progressbar(self, length=500, mode='determinate',
                                        maximum=self.total, style="Custom.Horizontal.TProgressbar")
        self.progress.pack(pady=5)

        self.timer_label = tk.Label(self, text="", font=("Arial", 12, "bold"),
                                    bg="#f9f9f9", fg="#D32F2F")
        self.timer_label.pack(pady=5)
        if self.modo == "contrarreloj":
            self.timer_label.config(text="⏱️ Tiempo restante: 60 s")
        else:
            self.timer_label.config(text="🌿 Modo libre (sin límite de tiempo)")

        self.descripcion_label = tk.Label(self, text="", font=("Arial", 14),
                                          wraplength=650, bg="#f9f9f9", fg="#333")
        self.descripcion_label.pack(pady=10)

        tk.Label(self, text="Tu expresión regular:", font=("Arial", 12),
                 bg="#f9f9f9", fg="#333").pack()
        self.regex_entry = tk.Entry(self, width=60, font=("Consolas", 12))
        self.regex_entry.pack(pady=5)

        botones_frame = tk.Frame(self, bg="#f9f9f9")
        botones_frame.pack(pady=10)

        tk.Button(botones_frame, text="✅ Probar", command=self.probar_regex,
                  bg="#4CAF50", fg="white", font=("Arial", 12),
                  width=12, relief="flat").grid(row=0, column=0, padx=5)

        tk.Button(botones_frame, text="➡️ Siguiente ejercicio", command=self.siguiente_ejercicio,
                  bg="#2196F3", fg="white", font=("Arial", 12),
                  width=20, relief="flat").grid(row=0, column=1, padx=5)

        tk.Button(botones_frame, text="🏁 Finalizar práctica", command=self.finalizar_practica,
                  bg="#FF9800", fg="white", font=("Arial", 12),
                  width=18, relief="flat").grid(row=0, column=2, padx=5)

        tk.Button(botones_frame, text="⬅ Volver al menú", command=self.volver_menu,
                  bg="#9C27B0", fg="white", font=("Arial", 12),
                  width=18, relief="flat").grid(row=0, column=3, padx=5)

        tk.Label(self, text="Resultados:", font=("Arial", 12, "bold"),
                 bg="#f9f9f9", fg="#333").pack(pady=(10, 0))
        self.resultado_area = scrolledtext.ScrolledText(self, width=85, height=12,
                                                        font=("Consolas", 11))
        self.resultado_area.pack(pady=5)

        self.mostrar_ejercicio()

    def actualizar_tiempo(self):
        if self.modo == "libre" or not self.temporizador_activo:
            return
        if self.tiempo_restante > 0:
            self.timer_label.config(text=f"⏱️ Tiempo restante: {self.tiempo_restante} s")
            self.tiempo_restante -= 1
            self.root.after(1000, self.actualizar_tiempo)
        else:
            self.temporizador_activo = False
            self.errores += 1
            self.actualizar_puntuacion()
            messagebox.showinfo("⏰ Tiempo agotado", "Se acabó el tiempo para este ejercicio.")
            self.siguiente_ejercicio()

    def mostrar_ejercicio(self):
        if self.indice >= self.total:
            self.finalizar_practica()
            return
        ej = ejercicios[self.indice]
        self.descripcion_label.config(text=ej["descripcion"])
        self.regex_entry.delete(0, tk.END)
        self.resultado_area.delete("1.0", tk.END)
        progreso_pct = int((self.aciertos / self.total) * 100)
        self.progreso_label.config(text=f"Progreso: {self.aciertos} / {self.total} ({progreso_pct}%)")
        self.progress['value'] = self.aciertos
        self.actualizar_puntuacion()
        if self.modo == "contrarreloj":
            self.tiempo_restante = 60
            self.temporizador_activo = True
            self.actualizar_tiempo()

    def actualizar_puntuacion(self):
        self.score_label.config(text=f"✅ Aciertos: {self.aciertos}   ❌ Errores: {self.errores}")

    def probar_regex(self):
        regex_usuario = self.regex_entry.get().strip()
        if not regex_usuario:
            messagebox.showwarning("Aviso", "Por favor, ingresa una expresión regular.")
            return
        try:
            patron = re.compile(regex_usuario)
        except re.error:
            messagebox.showerror("Error", "La expresión regular no es válida.")
            return

        ej = ejercicios[self.indice]
        resultados = f"🔍 Probando tu regex: {regex_usuario}\n\n"
        todos_validos = all(bool(patron.search(txt)) for txt in ej["ejemplos_validos"])
        todos_invalidos = all(not bool(patron.search(txt)) for txt in ej["ejemplos_invalidos"])

        for texto in ej["ejemplos_validos"]:
            r = bool(patron.search(texto))
            resultados += f"'{texto}' → {'✅ Correcto' if r else '❌ Incorrecto'} (debería coincidir)\n"
        for texto in ej["ejemplos_invalidos"]:
            r = bool(patron.search(texto))
            resultados += f"'{texto}' → {'✅ Correcto' if not r else '❌ Incorrecto'} (no debería coincidir)\n"

        if todos_validos and todos_invalidos:
            resultados += "\n🎉 ¡Excelente! Tu regex es correcta.\n"
            self.aciertos += 1
        else:
            resultados += "\n⚠️ Algunos resultados no coinciden con lo esperado.\n"
            self.errores += 1

        # 🚫 Se quitó la línea que mostraba la solución sugerida
        # resultados += f"\n💡 Solución sugerida: {ej['solucion']}"

        self.resultado_area.delete("1.0", tk.END)
        self.resultado_area.insert(tk.END, resultados)
        self.temporizador_activo = False
        self.actualizar_puntuacion()

    def siguiente_ejercicio(self):
        self.indice += 1
        self.mostrar_ejercicio()

    def finalizar_practica(self):
        self.pack_forget()
        self.finalizar_callback(self.aciertos, self.errores)

    def volver_menu(self):
        self.temporizador_activo = False
        self.pack_forget()
        self.volver_callback()


# === Control general de pantallas ===
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Práctica de Expresiones Regulares")
        self.root.geometry("900x650")
        self.root.configure(bg="#f9f9f9")
        self.actual_frame = None
        self.mostrar_menu()

    def limpiar_pantalla(self):
        if self.actual_frame is not None:
            self.actual_frame.destroy()

    def mostrar_menu(self):
        self.limpiar_pantalla()
        self.actual_frame = MenuPrincipal(self.root, self.iniciar_practica)

    def iniciar_practica(self, modo):
        self.limpiar_pantalla()
        self.actual_frame = RegexTrainerApp(self.root, self.mostrar_resumen, self.mostrar_menu, modo)

    def mostrar_resumen(self, aciertos, errores):
        self.limpiar_pantalla()
        self.actual_frame = ResumenFinal(self.root, self.mostrar_menu, aciertos, errores)


# === Ejecutar ===
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
