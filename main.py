import os
import csv
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.core.window import Window
from kivy.utils import platform

# POS मशीन की छोटी स्क्रीन के लिए बैकग्राउंड रंग (गहरा नीला/स्लेट)
Window.clearcolor = (0.1, 0.12, 0.15, 1)

class NandanvanPOS(BoxLayout):
    def _init_(self, **kwargs):
        super()._init_(orientation='vertical', padding=15, spacing=12, **kwargs)
        
        # टिकट के रेट (इन्हें आप अपनी ज़रूरत के अनुसार बदल सकते हैं)
        self.rates = {"Adult": 50, "Child": 20, "Camera": 100}
        self.counts = {"Adult": 0, "Child": 0, "Camera": 0}
        self.labels = {}

        # हेडर
        self.add_widget(Label(
            text="NANDANVAN JUNGLE SAFARI\n& BIRD PARK",
            font_size='20sp', bold=True, halign='center',
            size_hint_y=0.15, color=(0.2, 0.9, 0.4, 1)
        ))

        # टिकट चयन का सेक्शन
        grid = GridLayout(cols=3, spacing=10, size_hint_y=0.45)
        for item, price in self.rates.items():
            # नाम और रेट
            grid.add_widget(Label(
                text=f"{item}\n(Rs. {price})",
                font_size='18sp', bold=True, halign='center'
            ))
            
            # (-) और (+) बटन के लिए बॉक्स
            btn_box = BoxLayout(spacing=5)
            btn_minus = Button(text="-", font_size='24sp', bold=True, background_color=(0.8, 0.2, 0.2, 1))
            btn_minus.bind(on_press=lambda instance, x=item: self.update_count(x, -1))
            
            lbl_count = Label(text="0", font_size='22sp', bold=True)
            self.labels[item] = lbl_count
            
            btn_plus = Button(text="+", font_size='24sp', bold=True, background_color=(0.2, 0.7, 0.3, 1))
            btn_plus.bind(on_press=lambda instance, x=item: self.update_count(x, 1))
            
            btn_box.add_widget(btn_minus)
            btn_box.add_widget(lbl_count)
            btn_box.add_widget(btn_plus)
            grid.add_widget(btn_box)
            
            # आइटम का कुल योग
            grid.add_widget(Label(text="", size_hint_x=0.05))

        self.add_widget(grid)

        # कुल राशि (Total Amount)
        self.total_label = Label(
            text="TOTAL: Rs. 0",
            font_size='26sp', bold=True, size_hint_y=0.12,
            color=(1, 0.85, 0.1, 1)
        )
        self.add_widget(self.total_label)

        # प्रिंट और रीसेट बटन
        action_box = BoxLayout(spacing=10, size_hint_y=0.18)
        
        btn_reset = Button(
            text="CLEAR", font_size='18sp', bold=True,
            size_hint_x=0.35, background_color=(0.5, 0.5, 0.5, 1)
        )
        btn_reset.bind(on_press=self.reset_all)
        
        btn_print = Button(
            text="GENERATE & PRINT", font_size='20sp', bold=True,
            size_hint_x=0.65, background_color=(0.1, 0.6, 0.9, 1)
        )
        btn_print.bind(on_press=self.generate_ticket)
        
        action_box.add_widget(btn_reset)
        action_box.add_widget(btn_print)
        self.add_widget(action_box)

        # स्टेटस संदेश
        self.status_label = Label(text="Ready", font_size='14sp', size_hint_y=0.1, color=(0.7, 0.7, 0.7, 1))
        self.add_widget(self.status_label)

    def update_count(self, item, change):
        if self.counts[item] + change >= 0:
            self.counts[item] += change
            self.labels[item].text = str(self.counts[item])
            self.calculate_total()

    def calculate_total(self):
        total = sum(self.counts[item] * self.rates[item] for item in self.rates)
        self.total_label.text = f"TOTAL: Rs. {total}"
        return total

    def reset_all(self, instance=None):
        for item in self.counts:
            self.counts[item] = 0
            self.labels[item].text = "0"
        self.calculate_total()
        self.status_label.text = "Cleared"

    def generate_ticket(self, instance):
        total = self.calculate_total()
        if total == 0:
            self.status_label.text = "Please select at least 1 ticket!"
            return

        now = datetime.now()
        ticket_id = now.strftime("NV%Y%m%d%H%M%S")
        date_str = now.strftime("%d-%m-%Y %I:%M %p")

        # 1. ऑफलाइन डेटा सेव करना (CSV फ़ाइल में)
        self.save_record(ticket_id, date_str, total)

        # 2. 58mm थर्मल प्रिंटर के लिए रसीद टेक्स्ट तैयार करना
        receipt = (
            "================================\n"
            "     NANDANVAN TICKET PASS      \n"
            "================================\n"
            f"Ticket No: {ticket_id}\n"
            f"Date: {date_str}\n"
            "--------------------------------\n"
        )
        for item, count in self.counts.items():
            if count > 0:
                amt = count * self.rates[item]
                receipt += f"{item:<10} x {count:<3} = Rs.{amt}\n"
        
        receipt += (
            "--------------------------------\n"
            f"TOTAL PAID:        Rs. {total}\n"
            "================================\n"
            "   Thank You! Visit Again.      \n\n\n"
        )

        # 3. Android प्रिंटर पर भेजना
        self.print_receipt(receipt, ticket_id)
        self.reset_all()
        self.status_label.text = f"Saved & Sent to Print: {ticket_id}"

    def save_record(self, ticket_id, date_str, total):
        folder = "/sdcard/Download" if platform == 'android' else "."
        filepath = os.path.join(folder, "nandanvan_sales.csv")
        file_exists = os.path.isfile(filepath)
        
        with open(filepath, mode='a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["Ticket_ID", "Date_Time", "Adult", "Child", "Camera", "Total_Rs"])
            writer.writerow([
                ticket_id, date_str,
                self.counts["Adult"], self.counts["Child"], self.counts["Camera"], total
            ])

    def print_receipt(self, receipt_text, ticket_id):
        if platform == 'android':
            try:
                from jnius import autoclass
                # Android के इनबिल्ट प्रिंट या शेयर सर्विस का उपयोग
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                Intent = autoclass('android.content.Intent')
                String = autoclass('java.lang.String')
                
                intent = Intent()
                intent.setAction(Intent.ACTION_SEND)
                intent.putExtra(Intent.EXTRA_TEXT, String(receipt_text))
                intent.setType("text/plain")
                
                currentActivity = PythonActivity.mActivity
                chooser = Intent.createChooser(intent, String("Print Ticket via POS Printer"))
                currentActivity.startActivity(chooser)
            except Exception as e:
                self.status_label.text = f"Print Error: {str(e)}"
        else:
            print(receipt_text)

class TicketApp(App):
    def build(self):
        return NandanvanPOS()

if __name__ == '__main__':
    TicketApp().run()
