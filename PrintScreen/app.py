import threading
import time
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw

try:
    import mss
except Exception:
    mss = None

try:
    import keyboard
except Exception:
    keyboard = None


class ScreenCaptureApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Auto Screenshot Dataset Creator")
        self.resizable(False, False)

        self.capture_thread = None
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.counter = 0

        self._build_ui()

        if keyboard:
            try:
                keyboard.add_hotkey('F8', self.toggle_start_pause)
            except Exception:
                pass

    def _build_ui(self):
        frm = ttk.Frame(self, padding=10)
        frm.grid(row=0, column=0, sticky='nsew')

        # Capture area
        ttk.Label(frm, text='Capture area (X, Y, W, H)').grid(row=0, column=0, columnspan=4, sticky='w')
        self.entry_x = ttk.Entry(frm, width=8)
        self.entry_x.insert(0, '0')
        self.entry_x.grid(row=1, column=0)
        self.entry_y = ttk.Entry(frm, width=8)
        self.entry_y.insert(0, '0')
        self.entry_y.grid(row=1, column=1)
        self.entry_w = ttk.Entry(frm, width=8)
        self.entry_w.insert(0, '640')
        self.entry_w.grid(row=1, column=2)
        self.entry_h = ttk.Entry(frm, width=8)
        self.entry_h.insert(0, '480')
        self.entry_h.grid(row=1, column=3)

        # Resize target
        ttk.Label(frm, text='Final size (optional W x H)').grid(row=2, column=0, columnspan=4, sticky='w')
        self.entry_t_w = ttk.Entry(frm, width=8)
        self.entry_t_w.grid(row=3, column=0)
        self.entry_t_h = ttk.Entry(frm, width=8)
        self.entry_t_h.grid(row=3, column=1)
        ttk.Label(frm, text='(leave empty to keep original)').grid(row=3, column=2, columnspan=2, sticky='w')

        # FPS, limit, base name
        ttk.Label(frm, text='FPS').grid(row=4, column=0, sticky='w')
        self.entry_fps = ttk.Entry(frm, width=8)
        self.entry_fps.insert(0, '2')
        self.entry_fps.grid(row=5, column=0)

        ttk.Label(frm, text='Limit (images)').grid(row=4, column=1, sticky='w')
        self.entry_limit = ttk.Entry(frm, width=8)
        self.entry_limit.insert(0, '500')
        self.entry_limit.grid(row=5, column=1)

        ttk.Label(frm, text='Base name').grid(row=4, column=2, sticky='w')
        self.entry_basename = ttk.Entry(frm, width=16)
        self.entry_basename.insert(0, 'image')
        self.entry_basename.grid(row=5, column=2, columnspan=2, sticky='we')

        # Output folder
        ttk.Label(frm, text='Output folder').grid(row=6, column=0, columnspan=4, sticky='w')
        self.output_var = tk.StringVar()
        self.entry_output = ttk.Entry(frm, textvariable=self.output_var, width=40)
        self.entry_output.grid(row=7, column=0, columnspan=3, sticky='we')
        ttk.Button(frm, text='Browse', command=self.browse_folder).grid(row=7, column=3)

        # Controls
        self.btn_start = ttk.Button(frm, text='Start', command=self.start_capture)
        self.btn_start.grid(row=8, column=0, pady=(10, 0))
        self.btn_pause = ttk.Button(frm, text='Pause', command=self.toggle_start_pause)
        self.btn_pause.grid(row=8, column=1, pady=(10, 0))
        self.btn_reset = ttk.Button(frm, text='Reset', command=self.reset_capture)
        self.btn_reset.grid(row=9, column=2, pady=(6, 0))

        # Status and counter
        self.status_var = tk.StringVar(value='Paused')
        ttk.Label(frm, text='Status:').grid(row=8, column=2, sticky='e')
        self.lbl_status = ttk.Label(frm, textvariable=self.status_var)
        self.lbl_status.grid(row=8, column=3, sticky='w')

        self.counter_var = tk.StringVar(value='0')
        ttk.Label(frm, text='Captured:').grid(row=9, column=0, sticky='w')
        self.lbl_counter = ttk.Label(frm, textvariable=self.counter_var)
        self.lbl_counter.grid(row=9, column=1, sticky='w')

        # Preview
        ttk.Label(frm, text='Preview:').grid(row=10, column=0, sticky='w')
        self.preview_label = ttk.Label(frm)
        self.preview_label.grid(row=11, column=0, columnspan=4)

        # Area preview and select buttons
        ttk.Button(frm, text='Show Area', command=self.show_area_preview).grid(row=11, column=2, sticky='e')
        ttk.Button(frm, text='Select Area', command=self.select_area).grid(row=11, column=3, sticky='e')

        # Help
        ttk.Label(frm, text='Hotkey: F8 to Start/Pause (if keyboard available)').grid(row=12, column=0, columnspan=4, sticky='w', pady=(8,0))

    def browse_folder(self):
        d = filedialog.askdirectory()
        if d:
            self.output_var.set(d)

    def validate_inputs(self):
        try:
            x = int(self.entry_x.get())
            y = int(self.entry_y.get())
            w = int(self.entry_w.get())
            h = int(self.entry_h.get())
            fps = float(self.entry_fps.get())
            limit = int(self.entry_limit.get())
            basename = self.entry_basename.get().strip()
            out = self.output_var.get().strip()
        except Exception:
            messagebox.showerror('Invalid input', 'Please check numeric fields.')
            return None

        if not basename:
            messagebox.showerror('Invalid input', 'Base name cannot be empty.')
            return None
        if not out:
            messagebox.showerror('Invalid input', 'Please choose an output folder.')
            return None
        if fps <= 0:
            messagebox.showerror('Invalid input', 'FPS must be > 0.')
            return None
        if limit <= 0:
            messagebox.showerror('Invalid input', 'Limit must be > 0.')
            return None

        # target size
        t_w = self.entry_t_w.get().strip()
        t_h = self.entry_t_h.get().strip()
        if t_w == '' and t_h == '':
            target = None
        else:
            try:
                tw = int(t_w) if t_w else None
                th = int(t_h) if t_h else None
                if (tw is None) != (th is None):
                    messagebox.showerror('Invalid input', 'Provide both target W and H or leave both empty.')
                    return None
                target = (tw, th)
            except Exception:
                messagebox.showerror('Invalid input', 'Target size must be integers.')
                return None

        return dict(x=x, y=y, w=w, h=h, fps=fps, limit=limit, basename=basename, out=out, target=target)

    def start_capture(self):
        params = self.validate_inputs()
        if not params:
            return

        os.makedirs(params['out'], exist_ok=True)
        self.counter = 0
        self.counter_var.set('0')
        self.stop_event.clear()
        self.pause_event.clear()
        self.status_var.set('Running')

        self.capture_thread = threading.Thread(target=self._capture_loop, args=(params,), daemon=True)
        self.capture_thread.start()
        # store last params to allow reset to re-read/apply
        self.last_params = params

    def reset_capture(self):
        """Stop any running capture, reset counter to zero and re-read inputs."""
        # stop capture thread if running
        try:
            self.stop_event.set()
            # give the thread a moment to exit
            if self.capture_thread and self.capture_thread.is_alive():
                self.capture_thread.join(timeout=0.5)
        except Exception:
            pass

        # reset internal state
        self.capture_thread = None
        self.stop_event.clear()
        self.pause_event.clear()
        self.counter = 0
        self.counter_var.set('0')
        self.status_var.set('Paused')

        # re-read inputs and store as last_params if valid
        params = self.validate_inputs()
        if params:
            self.last_params = params

        # clear preview image
        try:
            self.preview_label.configure(image='')
            if hasattr(self, '_preview_photo'):
                del self._preview_photo
        except Exception:
            pass

    def toggle_start_pause(self):
        if self.capture_thread and self.capture_thread.is_alive():
            if not self.pause_event.is_set():
                self.pause_event.set()
                self.status_var.set('Paused')
            else:
                self.pause_event.clear()
                self.status_var.set('Running')
        else:
            # If no thread, start
            self.start_capture()

    def _capture_loop(self, params):
        if mss is None:
            messagebox.showerror('Missing dependency', 'mss is required for screen capture. Install from requirements.')
            self.status_var.set('Error')
            return

        with mss.mss() as sct:
            left = params['x']
            top = params['y']
            width = params['w']
            height = params['h']
            interval = 1.0 / params['fps']
            limit = params['limit']
            basename = params['basename']
            out = params['out']
            target = params['target']

            while not self.stop_event.is_set() and self.counter < limit:
                if self.pause_event.is_set():
                    time.sleep(0.1)
                    continue

                t0 = time.perf_counter()
                try:
                    region = {'left': left, 'top': top, 'width': width, 'height': height}
                    img = sct.grab(region)
                    # create PIL Image
                    im = Image.frombytes('RGB', img.size, img.rgb)
                    if target:
                        im = im.resize(target, Image.LANCZOS)

                    self.counter += 1
                    filename = os.path.join(out, f"{basename}{self.counter}.png")
                    im.save(filename)

                    # update UI preview and counter in main thread
                    self.after(0, self._update_ui_after_capture, im.copy(), self.counter)
                except Exception as e:
                    # stop on error
                    self.after(0, messagebox.showerror, 'Capture error', str(e))
                    self.stop_event.set()
                    break

                # maintain FPS
                t1 = time.perf_counter()
                elapsed = t1 - t0
                to_sleep = interval - elapsed
                if to_sleep > 0:
                    time.sleep(to_sleep)

            self.after(0, self._on_capture_finished)

    def show_area_preview(self):
        """Capture the full screen once, draw a red rectangle for the configured area and show it in preview."""
        if mss is None:
            messagebox.showerror('Missing dependency', 'mss is required for screen capture. Install from requirements.')
            return

        # read inputs (without full validation) to get coordinates
        try:
            x = int(self.entry_x.get())
            y = int(self.entry_y.get())
            w = int(self.entry_w.get())
            h = int(self.entry_h.get())
        except Exception:
            messagebox.showerror('Invalid input', 'Please check numeric fields for area.')
            return
        with mss.mss() as sct:
            # try to find a single monitor that fully contains the requested area
            monitor = None
            for m in sct.monitors[1:]:
                if x >= m['left'] and (x + w) <= (m['left'] + m['width']) and y >= m['top'] and (y + h) <= (m['top'] + m['height']):
                    monitor = m
                    break

            # if no single monitor fully contains the area, capture the virtual combined monitor
            if monitor is None:
                monitor = sct.monitors[0]

            img = sct.grab(monitor)
            full = Image.frombytes('RGB', img.size, img.rgb)

        # rectangle coordinates relative to the captured monitor
        if monitor is sct.monitors[0]:
            rel_x, rel_y = x, y
        else:
            rel_x, rel_y = x - monitor['left'], y - monitor['top']

        draw = ImageDraw.Draw(full)
        rect = (rel_x, rel_y, rel_x + w, rel_y + h)
        # outline in red, width 4
        for off in range(4):
            draw.rectangle((rect[0]-off, rect[1]-off, rect[2]+off, rect[3]+off), outline=(255, 0, 0))

        # scale to fit preview area
        disp = full.copy()
        disp.thumbnail((320, 240))
        self._preview_photo = ImageTk.PhotoImage(disp)
        self.preview_label.configure(image=self._preview_photo)

    def select_area(self):
        """Open a fullscreen selection window showing a screenshot and let the user drag to select an area."""
        if mss is None:
            messagebox.showerror('Missing dependency', 'mss is required for screen capture. Install from requirements.')
            return

        with mss.mss() as sct:
            monitor = sct.monitors[0]
            img = sct.grab(monitor)
            full = Image.frombytes('RGB', img.size, img.rgb)

        sel_win = tk.Toplevel(self)
        sel_win.overrideredirect(True)
        sel_win.attributes('-topmost', True)
        # place window to cover the virtual monitor
        sel_win.geometry(f"{monitor['width']}x{monitor['height']}+{monitor['left']}+{monitor['top']}")

        canvas = tk.Canvas(sel_win, width=monitor['width'], height=monitor['height'])
        canvas.pack()
        photo = ImageTk.PhotoImage(full)
        canvas.create_image(0, 0, anchor='nw', image=photo)
        sel_win._photo = photo

        rect = None
        start = {}

        def on_press(evt):
            nonlocal rect, start
            start['x'] = evt.x
            start['y'] = evt.y
            rect = canvas.create_rectangle(start['x'], start['y'], start['x'], start['y'], outline='red', width=2)

        def on_motion(evt):
            nonlocal rect
            if rect is not None:
                canvas.coords(rect, start['x'], start['y'], evt.x, evt.y)

        def on_release(evt):
            nonlocal rect, start
            if rect is None:
                sel_win.destroy()
                return
            x0, y0 = start['x'], start['y']
            x1, y1 = evt.x, evt.y
            lx, rx = sorted((x0, x1))
            ty, by = sorted((y0, y1))
            sel_win.destroy()

            # convert to screen coordinates using monitor offset
            screen_x = monitor['left'] + lx
            screen_y = monitor['top'] + ty
            width = rx - lx
            height = by - ty

            # update entries
            self.entry_x.delete(0, 'end')
            self.entry_x.insert(0, str(int(screen_x)))
            self.entry_y.delete(0, 'end')
            self.entry_y.insert(0, str(int(screen_y)))
            self.entry_w.delete(0, 'end')
            self.entry_w.insert(0, str(int(width)))
            self.entry_h.delete(0, 'end')
            self.entry_h.insert(0, str(int(height)))

            # update preview to show selection
            self.show_area_preview()

        def on_key(evt):
            # allow ESC to cancel
            if evt.keysym == 'Escape':
                sel_win.destroy()

        canvas.bind('<ButtonPress-1>', on_press)
        canvas.bind('<B1-Motion>', on_motion)
        canvas.bind('<ButtonRelease-1>', on_release)
        sel_win.bind('<Key>', on_key)
        sel_win.focus_set()

    def _update_ui_after_capture(self, pil_image, count):
        self.counter_var.set(str(count))
        # update preview (scale down for display)
        disp = pil_image.copy()
        disp.thumbnail((320, 240))
        self._preview_photo = ImageTk.PhotoImage(disp)
        self.preview_label.configure(image=self._preview_photo)

    def _on_capture_finished(self):
        self.status_var.set('Stopped')


if __name__ == '__main__':
    app = ScreenCaptureApp()
    app.mainloop()
