# SecureWatch/mobile_app/m22.py
import flet as ft
import requests
import threading
import time

AGENT_URL = "http://10.222.176.215" 

def main(page: ft.Page):
    page.title = "SecureWatch PRO Dashboard"
    page.theme_mode = "dark"
    page.scroll = "adaptive"
    page.window_width = 420
    page.window_height = 850

    # عناصر واجهة المستخدم
    cpu_text = ft.Text("CPU: --", size=15, weight="bold")
    mem_text = ft.Text("الذاكرة: --", size=15, weight="bold")
    temp_text = ft.Text("الحرارة: --", size=15, weight="bold")
    gpu_text = ft.Text("كرت الشاشة: --", size=15, weight="bold")
    
    proc_list = ft.ListView(expand=True, spacing=3, height=60)
    devices_list = ft.ListView(expand=True, spacing=5, height=120)
    cams_list = ft.ListView(expand=True, spacing=5, height=60)
    
    # قائمة الرادار السيبراني الحي الجديدة لعرض المواقع المستهدفة
    traffic_list = ft.ListView(expand=True, spacing=4, height=140)
    
    status_bar = ft.Text("🟢 المنظومة مستقرة والرادار يعمل...", color=ft.Colors.GREEN_ACCENT)
    block_input = ft.TextField(label="أدخل الموقع لحجبه نهائياً (مثال: tiktok.com)", text_size=13, expand=True)

    # دالة التحديث التلقائي اللحظي في الخلفية (تحدث المؤشرات + الرادار السيبراني معاً)
    def auto_refresh_loop():
        while True:
            try:
                # 1. تحديث بيانات العتاد والسيستم
                res = requests.get(f"{AGENT_URL}/api/status", timeout=1).json()
                cpu_text.value = f"💻 المعالج: {res['cpu_usage']}"
                mem_text.value = f"🧠 الذاكرة: {res['memory_usage']}"
                temp_text.value = f"🔥 الحرارة: {res['cpu_temp']}"
                gpu_text.value = f"🎮 كرت الشاشة: {res['gpu_usage']}"
                
                proc_list.controls.clear()
                for p in res['top_processes']:
                    proc_list.controls.append(ft.Text(f"• {p['name']} -> {p['memory_percent']:.1f}%", size=11))
                
                # 2. جلب حركة المرور الحية من الرادار السيبراني وعرضها
                traffic_res = requests.get(f"{AGENT_URL}/api/traffic", timeout=1).json()
                traffic_list.controls.clear()
                if traffic_res['traffic']:
                    for log in traffic_res['traffic']:
                        traffic_list.controls.append(ft.Text(f"👁️ {log}", size=11, color=ft.Colors.LIGHT_BLUE_ACCENT))
                else:
                    traffic_list.controls.append(ft.Text("🔍 لا يوجد زيارات مواقع حالياً.. الشبكة هادئة", size=11, italic=True))
                
                page.update()
            except:
                pass
            time.sleep(2)

    threading.Thread(target=auto_refresh_loop, daemon=True).start()

    def scan_network_devices(e):
        try:
            res = requests.get(f"{AGENT_URL}/api/network", timeout=2).json()
            devices_list.controls.clear()
            for d in res['devices']:
                icon = "📱" if d['type'] == "phone" else "💻" if d['type'] == "pc" else "📺" if d['type'] == "tv" else "🌐"
                def make_netcut_cmd(ip_addr): return lambda _: send_netcut(ip_addr, "block")
                devices_list.controls.append(
                    ft.Row([
                        ft.Text(f"{icon} {d['name']}\n   IP: {d['ip']} | MAC: {d['mac']}", size=11, expand=True),
                        ft.ElevatedButton("افصل النت", on_click=make_netcut_cmd(d['ip']), bgcolor=ft.Colors.RED_900, color=ft.Colors.WHITE)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                )
            status_bar.value = "✅ تم فحص أجهزة الراوتر الحية ديناميكياً."
        except: status_bar.value = "❌ فشل فحص الشبكة التلقائي!"
        page.update()

    def send_netcut(ip, action):
        try:
            res = requests.post(f"{AGENT_URL}/api/netcut", json={"ip": ip, "action": action}, timeout=2).json()
            status_bar.value = res['message']
        except: status_bar.value = "❌ تعذر إرسال أمر فصل الشبكة."
        page.update()

    def block_website(e):
        if not block_input.value: status_bar.value = "⚠️ يرجى كتابة نطاق الموقع أولاً!"; page.update(); return
        try:
            res = requests.post(f"{AGENT_URL}/api/block", json={"website": block_input.value}, timeout=2).json()
            status_bar.value = res['message']; block_input.value = ""
        except: status_bar.value = "❌ فشل حجب الموقع، تأكد من تشغيل المسؤول."
        page.update()

    def send_power_command(action_name):
        try:
            res = requests.post(f"{AGENT_URL}/api/command", json={"action": action_name}, timeout=2).json()
            status_bar.value = res['message']
        except: status_bar.value = f"❌ فشل تنفيذ أمر الطاقة: {action_name}"
        page.update()

    def load_cameras(e):
        try:
            res = requests.get(f"{AGENT_URL}/api/cameras", timeout=2).json()
            cams_list.controls.clear()
            for k, v in res['cameras'].items():
                cams_list.controls.append(ft.Text(f"📹 {v['name']} -> بث مجهز ومستقر", size=11))
            status_bar.value = "✅ تم تحميل قنوات الكاميرات المنزلية."
        except: status_bar.value = "❌ تعذر جلب بيانات الكاميرات!"
        page.update()

    page.add(
        ft.Text("🛡️ SecureWatch Central C2 PRO", size=20, weight="bold", color=ft.Colors.RED_ACCENT),
        status_bar,
        ft.Divider(color=ft.Colors.GREY_800),
        
        # قسم الرادار السيبراني الجديد وحركة البيانات
        ft.Text("📡 رادار حزمة البيانات الحية (كاشف زيارات أجهزة الراوتر):", weight="bold", size=13, color=ft.Colors.BLUE_ACCENT),
        traffic_list,
        ft.Divider(color=ft.Colors.GREY_800),
        
        ft.Text("📊 مؤشرات العتاد الحية (تحديث تلقائي):", weight="bold", size=12),
        ft.Row([cpu_text, mem_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ft.Row([temp_text, gpu_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        proc_list,
        ft.Divider(color=ft.Colors.GREY_800),
        
        ft.Text("🔌 إدارة طاقة وقيادة الكمبيوتر عن بعد:", weight="bold", size=12),
        ft.Row([
            ft.ElevatedButton("قفل الشاشة", on_click=lambda _: send_power_command("lock_pc")),
            ft.ElevatedButton("وضع النوم", on_click=lambda _: send_power_command("sleep"), bgcolor=ft.Colors.ORANGE_800),
        ], alignment=ft.MainAxisAlignment.SPACE_EVENLY),
        ft.Row([
            ft.ElevatedButton("إعادة تشغيل", on_click=lambda _: send_power_command("restart"), bgcolor=ft.Colors.BLUE_900),
            ft.ElevatedButton("إطفاء تام", on_click=lambda _: send_power_command("shutdown"), bgcolor=ft.Colors.RED_900),
        ], alignment=ft.MainAxisAlignment.SPACE_EVENLY),
        ft.Divider(color=ft.Colors.GREY_800),
        
        ft.Text("🌐 التحكم بأجهزة الشبكة والراوتر (ديناميكي):", weight="bold", size=12),
        devices_list,
        ft.FilledButton("فحص وتحديث أجهزة الشبكة", on_click=scan_network_devices, width=380),
        ft.Divider(color=ft.Colors.GREY_800),
        
        ft.Text("🚫 حجب مواقع الإنترنت (عدد غير محدود):", weight="bold", size=12),
        ft.Row([block_input, ft.IconButton(icon=ft.Icons.BLOCK, on_click=block_website, icon_color=ft.Colors.RED_ACCENT)]),
        ft.Divider(color=ft.Colors.GREY_800),
        
        ft.Text("📹 غرف المراقبة والمنظومة المنزلية:", weight="bold", size=12),
        cams_list,
        ft.FilledButton("تحميل قنوات البث الحي للكاميرات", on_click=load_cameras, width=380)
    )

ft.run(main)