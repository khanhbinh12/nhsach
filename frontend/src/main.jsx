import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import { GuestOrder, MyOrders, OrderDetail, Profile } from "./pages/Account";
import Admin from "./pages/Admin";
import { Login, Register } from "./pages/Auth";
import BookDetail from "./pages/BookDetail";
import BookList from "./pages/BookList";
import Cart from "./pages/Cart";
import Checkout from "./pages/Checkout";
import Home from "./pages/Home";
import { KhoUngDung } from "./store";
import "./styles.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <KhoUngDung>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Home />} />
            <Route path="sach" element={<BookList />} />
            <Route path="sach/:ma" element={<BookDetail />} />
            <Route path="gio-hang" element={<Cart />} />
            <Route path="dat-hang" element={<Checkout />} />
            <Route path="dang-nhap" element={<Login />} />
            <Route path="dang-ky" element={<Register />} />
            <Route path="tai-khoan" element={<Profile />} />
            <Route path="don-hang" element={<MyOrders />} />
            <Route path="don-hang/:ma" element={<OrderDetail />} />
            <Route path="don-vang-lai/:ma" element={<GuestOrder />} />
            <Route path="*" element={<p>Không tìm thấy trang. <Link to="/">Về trang chủ</Link></p>} />
          </Route>
          <Route path="quan-ly/*" element={<Admin />} />
        </Routes>
      </KhoUngDung>
    </BrowserRouter>
  </StrictMode>,
);
