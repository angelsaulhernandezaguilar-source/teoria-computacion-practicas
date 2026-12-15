import java.awt.Color;
import java.awt.Component;
import java.awt.Container;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.Window;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.PrintWriter;
import java.io.Serializable;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import javax.imageio.ImageIO;
import javax.swing.AbstractButton;
import javax.swing.JDialog;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JMenu;
import javax.swing.JMenuItem;
import javax.swing.JTable;
import javax.swing.JTextField;
import javax.swing.SwingUtilities;

/**
 * Prácticas 8 y 9: máquinas de Turing en la ventana real de JFLAP 7.1.
 *
 * Entrada: TSV con renglones
 *     archivo.jff  modo  cadenas  recorridos  carpeta de salida  límite de pasos
 * donde «modo» es «lenguaje» (Input > Multiple Run), «funcion» (Input > Multiple Run (Transducer)),
 * «ninguno» (no se abre la tabla, para las máquinas que no se detienen) o «abrir» (solo se intenta
 * abrir el archivo; si JFLAP no puede, el error queda en error.txt); «cadenas» son las
 * entradas separadas por comas (λ es la vacía) y «recorridos» una lista «clave=cadena:n» separada
 * por comas: la cadena que se recorre con Input > Step y cuántas veces se pulsa Step.
 *
 * Para cada máquina guarda en la carpeta:
 *   diagrama.png        la máquina en el editor;
 *   multiple.png        la tabla de Multiple Run con todas las cadenas;
 *   resultado.tsv       cadena, salida y resultado (Accept o Reject) leídos de esa tabla;
 *   corridas.tsv        cada cadena ejecutada con el simulador de JFLAP hasta que se detiene o hasta
 *                       el límite: resultado, pasos, estado y contenido final de cada cinta;
 *   paso-clave.png      las vistas de Step, una debajo de otra (todas si son pocas; si no, las
 *                       primeras y las últimas). Si la cadena no se acepta se pulsa Step una vez
 *                       más, para que JFLAP muestre la configuración detenida;
 *   paso-clave.tsv      la configuración de cada paso: estado y, por cinta, contenido y cabeza.
 *
 * Al abrir una máquina de Turing JFLAP pregunta de qué tipo es; un hilo responde «Standard Turing
 * Machine». Las ventanas se colocan fuera de la pantalla para no interrumpir al usuario.
 */
public class JflapTuring {
    static final int ANCHO = 1000, ALTO = 640;
    static final double ESCALA = 0.6;
    static final char BLANCO = automata.turing.Tape.BLANK;
    /** Respuesta al diálogo «Type of Turing machine»: 0 = Standard, 1 = with Building Blocks (-Dtipo=1). */
    static final int TIPO = Integer.getInteger("tipo", 0);
    /** Con -Dsalida=true, corridas.tsv incluye lo que JFLAP toma como salida (de la cabeza 1 al primer blanco). */
    static final boolean SALIDA = Boolean.getBoolean("salida");
    /** Segundos que se espera a que Multiple Run termine (-Despera=N). */
    static final int ESPERA = Integer.getInteger("espera", 60);

    static <T> void buscar(Container c, Class<T> tipo, List<T> encontrados) {
        for (Component h : c.getComponents()) {
            if (tipo.isInstance(h)) encontrados.add(tipo.cast(h));
            if (h instanceof Container) buscar((Container) h, tipo, encontrados);
        }
    }

    static <T> List<T> todos(Container c, Class<T> tipo) {
        List<T> r = new ArrayList<>();
        buscar(c, tipo, r);
        return r;
    }

    static AbstractButton boton(Container c, String texto) {
        for (AbstractButton b : todos(c, AbstractButton.class)) if (texto.equals(b.getText())) return b;
        return null;
    }

    static boolean tieneEtiqueta(Container c, String texto) {
        for (JLabel l : todos(c, JLabel.class)) if (l.getText() != null && l.getText().trim().startsWith(texto)) return true;
        return false;
    }

    static JMenuItem opcion(JFrame f, String texto) {
        for (int m = 0; m < f.getJMenuBar().getMenuCount(); m++) {
            JMenu menu = f.getJMenuBar().getMenu(m);
            for (int k = 0; menu != null && k < menu.getItemCount(); k++) {
                JMenuItem it = menu.getItem(k);
                if (it != null && texto.equals(it.getText())) return it;
            }
        }
        throw new IllegalStateException("No está la opción " + texto);
    }

    static BufferedImage foto(JFrame f) throws Exception {
        BufferedImage i = new BufferedImage(f.getWidth(), f.getHeight(), BufferedImage.TYPE_INT_RGB);
        SwingUtilities.invokeAndWait(() -> { Graphics2D g = i.createGraphics(); f.printAll(g); g.dispose(); });
        return i;
    }

    static void colocar(JFrame f) throws Exception {
        SwingUtilities.invokeAndWait(() -> { f.setLocation(-4000, -4000); f.setSize(ANCHO, ALTO); f.validate(); });
        Thread.sleep(400);
    }

    static String visible(String cadena) {
        return cadena.isEmpty() ? "λ" : cadena;
    }

    /** Responde los diálogos que JFLAP abre al cargar y simular una máquina de Turing. */
    static void atenderDialogos() {
        Thread hilo = new Thread(() -> {
            while (true) {
                try {
                    Thread.sleep(120);
                    for (Window w : Window.getWindows()) {
                        if (!(w instanceof JDialog) || !w.isVisible()) continue;
                        Container c = (Container) w;
                        if (tieneEtiqueta(c, "What type of Turing machine")) {
                            w.setLocation(-4000, -4000);
                            AbstractButton ok = boton(c, "OK");
                            List<javax.swing.JComboBox> listas = todos(c, javax.swing.JComboBox.class);
                            SwingUtilities.invokeAndWait(() -> {
                                if (!listas.isEmpty()) listas.get(0).setSelectedIndex(TIPO);
                                ok.doClick();
                            });
                        } else if (boton(c, "Yes") != null && todos(c, JTextField.class).isEmpty()) {
                            // «… configurations have been generated. Should we continue?»
                            AbstractButton si = boton(c, "Yes");
                            SwingUtilities.invokeAndWait(si::doClick);
                        }
                    }
                } catch (InterruptedException e) {
                    return;
                } catch (Exception e) {
                    e.printStackTrace(System.out);
                }
            }
        });
        hilo.setDaemon(true);
        hilo.start();
    }

    static Component activo(JFrame f) {
        return ((gui.environment.EnvironmentFrame) f).getEnvironment().getActive();
    }

    /** Input > Multiple Run: escribe las cadenas en la cinta 1, pulsa Run Inputs y lee la tabla. */
    static void multiple(JFrame f, String menu, int cintas, String[] cadenas, File carpeta) throws Exception {
        JMenuItem op = opcion(f, menu);
        SwingUtilities.invokeLater(op::doClick);
        Thread.sleep(900);
        Container panel = (Container) activo(f);
        JTable tabla = todos(panel, JTable.class).get(0);
        AbstractButton lambda = boton(panel, "Enter Lambda");
        for (int k = 0; k < cadenas.length; k++) {
            final int fila = k;
            // Enter Lambda deja en λ todas las cintas del renglón seleccionado; después se escribe la cinta 1.
            if (cintas > 1 || cadenas[k].isEmpty())
                SwingUtilities.invokeAndWait(() -> { tabla.changeSelection(fila, 0, false, false); lambda.doClick(); });
            if (!cadenas[k].isEmpty())
                SwingUtilities.invokeAndWait(() -> tabla.getModel().setValueAt(cadenas[fila], fila, 0));
        }
        SwingUtilities.invokeAndWait(tabla::clearSelection);
        AbstractButton correr = boton(panel, "Run Inputs");
        SwingUtilities.invokeLater(correr::doClick);
        int resultado = tabla.getModel().getColumnCount() - 1;
        for (int intento = 0; intento < ESPERA * 5; intento++) {
            Thread.sleep(200);
            Object ultimo = tabla.getModel().getValueAt(cadenas.length - 1, resultado);
            if (ultimo != null && !ultimo.toString().isEmpty()) break;
        }
        Thread.sleep(400);
        colocar(f);
        ImageIO.write(foto(f), "png", new File(carpeta, "multiple.png"));
        try (PrintWriter s = new PrintWriter(new File(carpeta, "resultado.tsv"), "UTF-8")) {
            s.print("cadena");
            for (int k = 1; k <= cintas; k++) s.print("\tsalida" + k);
            s.print("\tJFLAP\n");
            for (int k = 0; k < cadenas.length; k++) {
                s.print(visible(cadenas[k]));
                for (int c = 0; c < cintas; c++) {
                    Object v = tabla.getModel().getValueAt(k, cintas + c);
                    s.print("\t" + (v == null ? "" : v.toString()));
                }
                s.print("\t" + tabla.getModel().getValueAt(k, resultado) + "\n");
            }
        }
    }

    static automata.turing.TMConfiguration inicial(automata.turing.TMSimulator sim, int cintas, String cadena) {
        String[] entradas = new String[cintas];
        for (int k = 0; k < cintas; k++) entradas[k] = k == 0 ? cadena : "";
        return (automata.turing.TMConfiguration) sim.getInitialConfigurations(entradas)[0];
    }

    static String recortar(String cinta) {
        int a = 0, b = cinta.length();
        while (a < b && cinta.charAt(a) == BLANCO) a++;
        while (b > a && cinta.charAt(b - 1) == BLANCO) b--;
        return cinta.substring(a, b);
    }

    /** Ejecuta cada cadena con el simulador de JFLAP (el mismo que usan Step y Multiple Run) y anota cómo termina. */
    static void corridas(automata.Automaton aut, int cintas, String[] cadenas, int limite, File carpeta) throws Exception {
        try (PrintWriter s = new PrintWriter(new File(carpeta, "corridas.tsv"), "UTF-8")) {
            s.print("cadena\tJFLAP\tpasos\testado");
            for (int k = 1; k <= cintas; k++) s.print("\tcinta" + k);
            if (SALIDA) s.print("\tsalida");
            s.print("\n");
            for (String cadena : cadenas) {
                automata.turing.TMSimulator sim = new automata.turing.TMSimulator(aut);
                automata.turing.TMConfiguration c = inicial(sim, cintas, cadena);
                int pasos = 0;
                String como = "Running";
                while (true) {
                    if (c.isAccept()) { como = "Accept"; break; }
                    if (pasos >= limite) break;
                    List<automata.Configuration> sig = sim.stepConfiguration(c);
                    if (sig.isEmpty() || ((automata.turing.TMConfiguration) sig.get(0)).isHalted()) { como = "Reject"; break; }
                    c = (automata.turing.TMConfiguration) sig.get(sig.size() - 1);
                    pasos++;
                }
                s.print(visible(cadena) + "\t" + como + "\t" + pasos + "\t" + c.getCurrentState().getName());
                for (automata.turing.Tape t : c.getTapes()) s.print("\t" + recortar(t.getContents()));
                if (SALIDA) s.print("\t" + c.getTapes()[0].getOutput());
                s.print("\n");
            }
        }
    }

    /** Input > Step con una cadena: un volcado de la configuración por paso y las vistas elegidas. */
    static void pasos(JFrame f, int cintas, String clave, String cadena, int n, File carpeta) throws Exception {
        JMenuItem op = opcion(f, "Step...");
        SwingUtilities.invokeLater(op::doClick);
        Thread.sleep(700);
        for (Window w : Window.getWindows()) {
            if (w instanceof JDialog && w.isVisible() && !todos((Container) w, JTextField.class).isEmpty()) {
                w.setLocation(-4000, -4000);
                JTextField t = todos((Container) w, JTextField.class).get(0);
                AbstractButton ok = boton((Container) w, "OK");
                SwingUtilities.invokeAndWait(() -> t.setText(cadena));
                SwingUtilities.invokeLater(ok::doClick);
            }
        }
        Thread.sleep(1200);
        colocar(f);
        Container panel = (Container) activo(f);
        gui.sim.ConfigurationPane configs = todos(panel, gui.sim.ConfigurationPane.class).get(0);
        AbstractButton paso = boton(panel, "Step");
        List<BufferedImage> fotos = new ArrayList<>();
        List<Integer> numeros = new ArrayList<>();
        try (PrintWriter s = new PrintWriter(new File(carpeta, "paso-" + clave + ".tsv"), "UTF-8")) {
            s.print("paso\testado");
            for (int k = 1; k <= cintas; k++) s.print("\tcinta" + k + "\tcabeza" + k);
            s.print("\tsituacion\n");
            for (int k = 0; k <= n; k++) {
                boolean retrato = n <= 12 || k <= 3 || k >= n - 2;
                if (k > 0) {
                    SwingUtilities.invokeAndWait(paso::doClick);
                    Thread.sleep(retrato ? 300 : 25);
                }
                if (retrato) {
                    fotos.add(foto(f));
                    numeros.add(k);
                }
                automata.turing.TMConfiguration c = (automata.turing.TMConfiguration) configs.getConfigurations()[0];
                s.print(k + "\t" + c.getCurrentState().getName());
                for (automata.turing.Tape t : c.getTapes()) s.print("\t" + t.getContents() + "\t" + t.getTapeHead());
                s.print("\t" + (c.isAccept() ? "acepta" : configs.getState(c) == 0 ? "activa" : "detenida") + "\n");
            }
            // Si la máquina no aceptó, un Step más no cambia la configuración: JFLAP la marca como detenida (rechazo).
            automata.turing.TMConfiguration ultima = (automata.turing.TMConfiguration) configs.getConfigurations()[0];
            // Con «gen» y «ciclo» la máquina sigue activa después de n pasos: no hay nada detenido que mostrar.
            if (!ultima.isAccept() && !clave.equals("gen") && !clave.equals("ciclo")) {
                SwingUtilities.invokeAndWait(paso::doClick);
                Thread.sleep(300);
                fotos.add(foto(f));
                numeros.add(-1);
            }
        }
        int w = (int) (ANCHO * ESCALA), h = (int) (ALTO * ESCALA), banda = 22;
        BufferedImage m = new BufferedImage(w, (h + banda) * fotos.size(), BufferedImage.TYPE_INT_RGB);
        Graphics2D g = m.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BICUBIC);
        g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
        for (int k = 0; k < fotos.size(); k++) {
            int y = k * (h + banda);
            g.setColor(new Color(40, 60, 90));
            g.fillRect(0, y, w, banda);
            g.setColor(Color.WHITE);
            g.setFont(new Font("SansSerif", Font.BOLD, 13));
            g.drawString("JFLAP 7.1, Step. Entrada: " + visible(cadena) + (numeros.get(k) < 0
                    ? ". Step otra vez: no hay transición, la máquina se detiene y rechaza"
                    : ". Paso " + numeros.get(k) + " de " + n), 8, y + 16);
            g.drawImage(fotos.get(k), 0, y + banda, w, h, null);
        }
        g.dispose();
        ImageIO.write(m, "png", new File(carpeta, "paso-" + clave + ".png"));
    }

    static void uno(String jff, String modo, String[] cadenas, String[] recorridos, File carpeta, int limite) throws Exception {
        carpeta.mkdirs();
        automata.Automaton aut;
        try {
            aut = (automata.Automaton) new file.XMLCodec().decode(new File(jff), null);
        } catch (Throwable e) {
            // El archivo no se pudo abrir en esta versión de JFLAP: se deja constancia del error.
            try (PrintWriter s = new PrintWriter(new File(carpeta, "error.txt"), "UTF-8")) {
                s.print("JFLAP 7.1 no pudo abrir " + new File(jff).getName() + ":\n" + e + "\n");
                for (int k = 0; k < Math.min(8, e.getStackTrace().length); k++) s.print("\tat " + e.getStackTrace()[k] + "\n");
            }
            if (modo.equals("abrir")) return;
            throw e;
        }
        int cintas = ((automata.turing.TuringMachine) aut).tapes();
        JFrame[] marco = new JFrame[1];
        SwingUtilities.invokeAndWait(() -> marco[0] = gui.environment.FrameFactory.createFrame((Serializable) aut));
        JFrame f = marco[0];
        colocar(f);
        ImageIO.write(foto(f), "png", new File(carpeta, "diagrama.png"));
        if (modo.equals("lenguaje")) multiple(f, "Multiple Run", cintas, cadenas, carpeta);
        if (modo.equals("funcion")) multiple(f, "Multiple Run (Transducer)", cintas, cadenas, carpeta);
        corridas(aut, cintas, cadenas, limite, carpeta);
        for (String r : recorridos) {
            if (r.isEmpty()) continue;
            int igual = r.indexOf('='), corte = r.lastIndexOf(':');
            String cadena = r.substring(igual + 1, corte);
            pasos(f, cintas, r.substring(0, igual), cadena.equals("λ") ? "" : cadena, Integer.parseInt(r.substring(corte + 1)), carpeta);
        }
        SwingUtilities.invokeAndWait(f::dispose);
    }

    static String[] lista(String texto) {
        if (texto.isEmpty()) return new String[0];
        String[] partes = texto.split(",", -1);
        for (int k = 0; k < partes.length; k++) if (partes[k].equals("λ")) partes[k] = "";
        return partes;
    }

    public static void main(String[] a) throws Exception {
        // JOptionPane usa el idioma del sistema («Aceptar»); en inglés el botón es «OK», como en JFLAP.
        java.util.Locale.setDefault(java.util.Locale.ENGLISH);
        javax.swing.JComponent.setDefaultLocale(java.util.Locale.ENGLISH);
        SwingUtilities.invokeAndWait(gui.action.NewAction::showNew);
        for (Window w : Window.getWindows()) w.setVisible(false);
        atenderDialogos();
        int errores = 0;
        for (String linea : Files.readAllLines(Paths.get(a[0]), StandardCharsets.UTF_8)) {
            String[] p = linea.split("\t", -1);
            if (p.length < 6) continue;
            try {
                uno(p[0], p[1], lista(p[2]), p[3].split(","), new File(p[4]), Integer.parseInt(p[5]));
                System.out.println("ok\t" + p[4]);
            } catch (Throwable e) {
                errores++;
                System.out.println("error\t" + p[4] + "\t" + e);
                e.printStackTrace(System.out);
            }
            for (Window w : Window.getWindows()) if (w.isVisible()) w.dispose();
        }
        System.exit(errores == 0 ? 0 : 1);
    }
}
