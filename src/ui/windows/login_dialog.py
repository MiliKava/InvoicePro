from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFormLayout
)
from PyQt5.QtCore import Qt

class AdminLoginDialog(QDialog):
    def __init__(self, auth_service, parent=None):
        super().__init__(parent)
        self.auth_service = auth_service
        self.setWindowTitle("Admin Verification Required")
        self.setFixedSize(320, 150)
        
        layout = QVBoxLayout(self)
        
        lbl = QLabel("Enter Admin PIN:")
        lbl.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(lbl)
        
        self.pin_input = QLineEdit()
        self.pin_input.setEchoMode(QLineEdit.Password)
        self.pin_input.setStyleSheet("padding: 8px; font-size: 14px;")
        layout.addWidget(self.pin_input)
        
        btn_layout = QHBoxLayout()
        verify_btn = QPushButton("Verify")
        verify_btn.clicked.connect(self.verify)
        verify_btn.setStyleSheet("background-color: #10b981; color: white; padding: 6px; font-weight: bold;")
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(verify_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
    def verify(self):
        pin = self.pin_input.text()
        if self.auth_service.verify_password(pin):
            self.accept()
        else:
            QMessageBox.warning(self, "Access Denied", "Incorrect Admin PIN!")

class ChangePasswordDialog(QDialog):
    def __init__(self, auth_service, parent=None):
        super().__init__(parent)
        self.auth_service = auth_service
        self.setWindowTitle("Change Admin PIN")
        self.setFixedSize(350, 220)
        
        layout = QFormLayout(self)
        layout.setSpacing(15)
        
        self.current_input = QLineEdit()
        self.current_input.setEchoMode(QLineEdit.Password)
        
        self.new_input = QLineEdit()
        self.new_input.setEchoMode(QLineEdit.Password)
        
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        
        layout.addRow("Current PIN:", self.current_input)
        layout.addRow("New PIN:", self.new_input)
        layout.addRow("Confirm PIN:", self.confirm_input)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
        
    def save(self):
        curr = self.current_input.text()
        new_p = self.new_input.text()
        conf = self.confirm_input.text()
        
        if not curr or not new_p or not conf:
            QMessageBox.warning(self, "Error", "All fields are required!")
            return
            
        if new_p != conf:
            QMessageBox.warning(self, "Error", "New PIN and Confirm PIN do not match!")
            return
            
        if self.auth_service.change_password(curr, new_p):
            QMessageBox.information(self, "Success", "Admin PIN updated successfully!")
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Incorrect current PIN!")
