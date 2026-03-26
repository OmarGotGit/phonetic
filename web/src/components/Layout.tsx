import { NavLink, Outlet } from "react-router-dom";

export default function Layout() {
  return (
    <>
      <nav className="nav">
        <NavLink to="/perception" className="nav-link">
          Perception
        </NavLink>
        <NavLink to="/cases" className="nav-link">
          Gender
        </NavLink>
      </nav>
      <Outlet />
    </>
  );
}
