import subprocess
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QVBoxLayout, QWidget, QGridLayout, QStackedWidget

from qfluentwidgets import PushButton, ComboBox, ListWidget, \
    BodyLabel, LineEdit, PrimaryPushButton, FluentIcon, Pivot

from storage.network_storage import NetworkStorage
from services.hamachi import HamachiService


class Window(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.has_joined = None
        self.network_storage = NetworkStorage()

        layout = QGridLayout()
        self.setLayout(layout)

        self.start_btn = PushButton("Start service 󱘖")
        self.start_btn.clicked.connect(self.start_service)

        self.status = BodyLabel('Status ')
        self.status.setContentsMargins(10, 0, 0, 0)


        self.pivot = Pivot()
        self.pivot.addItem(routeKey="Create", text="Create", onClick=lambda: (
            self.stack.setCurrentIndex(0),
            self.status.clear()
        ))
        self.pivot.addItem(routeKey="Join", text="Join", onClick=lambda: self.stack.setCurrentIndex(1))

        self.pivot.setMaximumWidth(100)
        self.pivot.setCurrentItem("Create")

        self.stack = QStackedWidget()


        create_widget = QWidget()
        create_layout = QVBoxLayout(create_widget)

        self.label_create = BodyLabel('Create Network')

        self.create_network_name_input = LineEdit()
        self.create_network_name_input.setPlaceholderText("Network name")

        self.create_network_password_input = LineEdit()
        self.create_network_password_input.setPlaceholderText("Password")

        self.network_list = ListWidget()
        self.network_list.addItems(self.network_storage.get_created_names)
        self.network_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.delete_network_button = PushButton('Delete network')
        self.delete_network_button.clicked.connect(self.delete_network)

        self.create_button = PrimaryPushButton(FluentIcon.SEND, 'Create')
        self.create_button.clicked.connect(self.create_network)

        create_layout.addWidget(self.label_create)
        create_layout.addWidget(self.create_network_name_input)
        create_layout.addWidget(self.create_network_password_input)
        create_layout.addWidget(self.network_list)
        create_layout.addStretch(1)
        create_layout.addWidget(self.delete_network_button)
        create_layout.addWidget(self.create_button)
        self.stack.addWidget(create_widget)


        # Widget 2
        join_widget = QWidget()
        join_layout = QVBoxLayout(join_widget)

        self.combobox = ComboBox()
        self.combobox.addItems(self.network_storage.get_joined_names)
        self.combobox.setFixedWidth(200)



        self.label = BodyLabel('Join')
        self.join_network_name_input = LineEdit()
        self.join_network_name_input.setPlaceholderText("Name network")

        self.join_network_password_input = LineEdit()
        self.join_network_password_input.setPlaceholderText("Password")

        self.delete_button = PushButton("Remove connection ")
        self.delete_button.setStyleSheet("background-color: #ff7765; color: black; border: none; border-radius: 5px; padding: 6px;")
        self.delete_button.clicked.connect(self.delete_join_connection)

        self.join_button = PrimaryPushButton(FluentIcon.SEND, 'Join')
        self.join_button.clicked.connect(self.join_network)


        join_layout.addWidget(self.combobox, alignment=Qt.AlignmentFlag.AlignLeft)

        join_layout.addWidget(self.label)
        join_layout.addWidget(self.join_network_name_input)
        join_layout.addWidget(self.join_network_password_input)
        join_layout.addStretch(1)
        join_layout.addWidget(self.delete_button)
        join_layout.addWidget(self.join_button)

        self.stack.addWidget(join_widget)

       # layout.addWidget(self.start_btn, 0, 0)
        layout.addWidget(self.status, 3, 0)
        layout.addWidget(self.pivot, 1, 0)
        layout.addWidget(self.stack, 4, 0)

        self.show()

    def closeEvent(self, event):
        if self.has_joined:
            for network_name in self.get_joined_names:
                res = subprocess.run(
                    ["hamachi", "leave", network_name],
                    capture_output=True,
                    text=True
                )
                print(f"Leaving network {network_name}: {res.stdout.strip()}")

        event.accept()

    def check_status_service(self):
        try:
            result = subprocess.run(
                ["systemctl", "is-active", "logmein-hamachi"],
                text=True,
                capture_output=True
            )
            status = result.stdout.strip()
            print(status)
            return status  # active, inactive, failed
        except subprocess.CalledProcessError:
            return "unknown"

    def start_service(self):
        status = self.check_status_service()

        if status == "inactive":
            print("Starting Hamachi service...")
            subprocess.run(["sudo", "systemctl", "start", "logmein-hamachi"], timeout=5)

            new_status = self.check_status_service()
            print("Service status after start:", new_status)

        elif status == "active":
            print("Stopping Hamachi service...")
            subprocess.run(["sudo", "systemctl", "stop", "logmein-hamachi"], timeout=5)
            new_status = self.check_status_service()
            print("Service status after stop:", new_status)




    def create_network(self):
        network_name = self.create_network_name_input.text()
        network_pass = self.create_network_password_input.text()

        result = HamachiService.create(network_name, network_pass)
        if result['success']:
            self.network_storage.add_created(name=network_name, password=network_pass)

            self.create_network_name_input.clear()
            self.create_network_password_input.clear()

            self.status.setStyleSheet('color: #65ff89')
            self.status.setText(result['stdout'])
            self.refresh_created_list()

            return

        self.status.setStyleSheet('color: #ff7765')
        self.status.setText(result['stdout'])


    def delete_network(self):
        item = self.network_list.currentItem()
        if not item:
            return

        name = item.text()

        res = HamachiService.delete(name)
        if res.returncode != 0:
            self.status.setText(f"Не удалось удалить сеть - {res.stdout}")
            return

        self.network_storage.delete_created(name)
        self.refresh_created_list()
        self.status.setText("Network deleted")


    def refresh_created_list(self):
        self.network_list.clear()
        self.network_list.addItems(self.network_storage.get_created_names)

    def refresh_joined(self):
        self.combobox.clear()
        self.combobox.addItems(self.network_storage.get_joined_names)


    def join_network(self):
        name = self.join_network_name_input.text() or self.combobox.currentText()
        password = self.join_network_password_input.text() or self.network_storage.get_password(name)

        if not name or not password:
            self.status.setText("Нет данных для подключения")
            return

        res = HamachiService.join(name, password)
        if res.returncode == 0:
            if "failed" not in res.stdout.lower() and "error" not in res.stdout.lower():
                self.network_storage.add_joined(name, password)
                self.has_joined = True
                self.join_button.setText("Leave")
                self.join_button.clicked.disconnect()
                self.join_button.clicked.connect(self.leave_network)

                self.refresh_joined()
                self.status.setStyleSheet("color: #65ff89");
                self.status.setText(str(res.stdout))
                print(res)
                return
            self.status.setStyleSheet("color: #ff7765");
            self.status.setText(str(res.stdout))
        self.status.setStyleSheet("color: #ff7765");
        self.status.setText(str(res.stdout))



    def leave_network(self):
        name = self.combobox.currentText()
        if not name:
            return

        res = HamachiService.leave(name)
        if res.returncode == 0:
            # self.network_storage.delete_joined(name)
            self.has_joined = False
            self.join_button.setText("Join")
            self.join_button.clicked.disconnect()
            self.join_button.clicked.connect(self.join_network)

            self.refresh_joined()
            self.status.setText("Left network")

    def delete_join_connection(self):
        name = self.combobox.currentText()

        if not name:
            return

        self.leave_network()
        self.network_storage.delete_joined(name)
        self.refresh_joined()


