# main.py - main application window and page router for ActiFind
import customtkinter as ctk

import auth
import components as k
import storage
from pages_a import StartPage, AdminPage, NotificationsPage
from pages_b import (
    HomePage, ExplorePage, SearchPage, NearbyPage, DetailPage, WishlistPage,
)
from pages_c import (
    JoinPage, MemberCardPage, MePage, EditProfilePage,
    CreateCommunityPage, OwnerDashboardPage, ManageCommunitiesPage,
)

WIDTH = 380
HEIGHT = 680

# Registry of named pages used by app.open_page(name, **data)
PAGES = {
    "home": HomePage,
    "explore": ExplorePage,
    "search": SearchPage,
    "nearby": NearbyPage,
    "detail": DetailPage,
    "wishlist": WishlistPage,
    "notifications": NotificationsPage,
    "join": JoinPage,
    "card": MemberCardPage,
    "me": MePage,
    "edit_profile": EditProfilePage,
    "create": CreateCommunityPage,
    "dashboard": OwnerDashboardPage,
    "manage": ManageCommunitiesPage,
    "admin": AdminPage,
}


class ActiFindApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        self.title("ActiFind")
        self.geometry(f"{WIDTH}x{HEIGHT}")
        self.resizable(False, False)
        self.configure(fg_color=k.WHITE)

        self.active_account = None   # currently signed-in Account
        self.current_page = None     # active CTkFrame widget
        self.current_state = None    # (page_class, data_dict)
        self.history = []            # stack of previous (page_class, data_dict)

        storage.prepare_data()
        self.show_page(StartPage)

    # Switch to a page class, saving the previous state into history
    def show_page(self, page_class, **data):
        target = (page_class, data)
        if self.current_state is not None and self.current_state != target:
            self.history.append(self.current_state)
            if len(self.history) > 30:
                self.history.pop(0)
        self.mount_page(page_class, data)

    # Destroy old page frame and mount the new page
    def mount_page(self, page_class, data):
        if self.current_page is not None:
            self.current_page.destroy()
        self.current_state = (page_class, data)
        self.current_page = page_class(self, self, **data)
        self.current_page.pack(fill="both", expand=True)

    # Open a registered page by its short name (e.g. "home", "detail")
    def open_page(self, name, **data):
        page_class = PAGES.get(name)
        if page_class is not None:
            self.show_page(page_class, **data)

    # Jump straight to Home after Sign In (clears auth history)
    def open_home(self):
        self.history = []
        self.current_state = None
        self.show_page(HomePage)

    # Navigate back to the previous page
    def go_back(self):
        if len(self.history) > 0:
            prev_class, prev_data = self.history.pop()
            self.mount_page(prev_class, prev_data)
            return
        if self.active_account is None:
            self.show_page(StartPage)
        elif auth.is_admin(self.active_account):
            self.show_page(AdminPage)
        else:
            self.show_page(HomePage)

    # Clear active session and return to Start page
    def sign_out(self):
        self.active_account = None
        self.history = []
        self.current_state = None
        self.show_page(StartPage)


if __name__ == "__main__":
    app = ActiFindApp()
    app.mainloop()