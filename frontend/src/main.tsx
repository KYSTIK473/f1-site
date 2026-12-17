import { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import { Catalog, Detail, Home, NotFound } from './features/catalog'
import { Admin } from './features/admin'
import { Championship, Game, Reports } from './features/statistics'
import './style.css'

const links = [
  ['/', 'Обзор'],
  ['/catalog/seasons', 'Каталог'],
  ['/standings', 'Зачёты'],
  ['/reports', 'Аналитика'],
  ['/game', 'Grill the Grid'],
]
function Site() {
  const { pathname, hash } = useLocation()
  const [menu, setMenu] = useState(false)
  useEffect(() => {
    setMenu(false)
    if (hash) document.getElementById(hash.slice(1))?.scrollIntoView()
    else window.scrollTo(0, 0)
    if (pathname === '/') document.title = 'F1 Stats — Архив чемпионата'
  }, [pathname, hash])
  return (
    <>
      <a className="skip-link" href="#content">
        К содержимому
      </a>
      <header className="topbar" id="top">
        <div className="nav-wrap">
          <Link to="/" className="brand" aria-label="F1 Stats — главная">
            <i className="brand-mark" aria-hidden="true">
              <i />
              <i />
              <i />
            </i>
            F1 <span>STATS</span>
          </Link>
          <button
            className="menu-toggle"
            aria-expanded={menu}
            aria-controls="site-navigation"
            onClick={() => setMenu(!menu)}
          >
            Меню ☰
          </button>
          <nav id="site-navigation" className={menu ? 'open' : ''} aria-label="Основная навигация">
            {links.map(([to, title]) => (
              <NavLink
                key={to}
                to={to}
                end={to === '/'}
                className={({ isActive }) =>
                  isActive || (to.startsWith('/catalog') && pathname.startsWith('/catalog')) ? 'active' : ''
                }
              >
                {title}
              </NavLink>
            ))}
          </nav>
          <Link className={'admin-link' + (pathname === '/admin' ? ' active' : '')} to="/admin">
            Управление <span aria-hidden="true">↗</span>
          </Link>
        </div>
      </header>
      <main id="content" tabIndex={-1}>
        <Routes>
          <Route index element={<Home />} />
          <Route path="/catalog/:kind" element={<Catalog />} />
          <Route path="/catalog/:kind/:id" element={<Detail />} />
          <Route path="/standings" element={<Championship />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/game" element={<Game />} />
          <Route path="/admin" element={<Admin />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <footer>
        <div className="wrap">
          <span>
            F1 <b>STATS</b>
          </span>
          <p>
            Архив подготовлен по данным <a href="https://github.com/f1db/f1db">F1DB</a> ·{' '}
            <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">
              CC BY 4.0
            </a>
          </p>
          <a href="#top">К началу ↑</a>
        </div>
      </footer>
    </>
  )
}
createRoot(document.getElementById('root')!).render(
  <BrowserRouter>
    <Site />
  </BrowserRouter>,
)
