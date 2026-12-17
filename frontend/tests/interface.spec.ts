import { expect, test } from '@playwright/test'

test('мобильная навигация, пустой календарь и ошибка входа', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 })
  await page.route('**/api/**', async (route) => {
    const path = new URL(route.request().url()).pathname
    if (path.startsWith('/api/auth/')) {
      await route.fulfill({ status: 401, json: { detail: 'Неверное имя или пароль' } })
    } else {
      await route.fulfill({ json: { items: [], total: 0, limit: 100, offset: 0 } })
    }
  })
  await page.goto('/')
  const home = page.getByRole('link', { name: 'F1 Stats — главная', exact: true })
  await expect(home).toHaveText('F1 STATS')
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('АрхивФормулы-1')
  await expect(page.getByText(/Список появится после импорта/)).toBeVisible()
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBeTruthy()
  await page.getByRole('button', { name: 'Меню' }).click()
  await page.getByRole('link', { name: 'Каталог' }).click()
  await expect(page.getByText('По выбранным условиям записей нет.')).toBeVisible()
  await page.getByRole('link', { name: 'Управление' }).click()
  await page.getByLabel('Имя пользователя').fill('test')
  await page.getByLabel('Пароль').fill('wrong')
  await page.getByRole('button', { name: 'Войти' }).click()
  await expect(page.getByRole('alert')).toHaveText('Неверное имя или пароль')
})

test('отчёт запрашивает следующую страницу и различает ноль и пропуск', async ({ page }) => {
  await page.route('**/api/**', async (route) => {
    const req = new URL(route.request().url())
    if (req.pathname === '/api/seasons')
      return route.fulfill({ json: { items: [{ id: 7, year: 2024 }], total: 1, limit: 100, offset: 0 } })
    if (req.pathname === '/api/reports')
      return route.fulfill({
        json: { items: [{ key: 'comparison', title: 'Два регламента', description: 'Сравнение очков' }] },
      })
    const offset = Number(req.searchParams.get('offset'))
    return route.fulfill({
      json: {
        columns: [
          { key: 'driver_name', label: 'Пилот' },
          { key: 'points', label: 'Очки' },
        ],
        items: offset
          ? [{ driver_name: 'Пилот 31', points: null }]
          : Array.from({ length: 30 }, (_, i) => ({ driver_name: 'Пилот ' + (i + 1), points: 0 })),
        total: 31,
        refreshed_at: null,
      },
    })
  })
  await page.goto('/reports')
  await expect(page.getByRole('row', { name: 'Пилот 30 0', exact: true })).toBeVisible()
  await page.getByRole('button', { name: 'Далее' }).click()
  await expect(page.getByRole('row', { name: 'Пилот 31 Нет данных' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Далее' })).toBeDisabled()
})

test('отчёт различает пит-лейн, неизвестный старт и нулевую разницу', async ({ page }) => {
  await page.route('**/api/**', (route) => {
    const path = new URL(route.request().url()).pathname
    if (path === '/api/seasons') return route.fulfill({ json: { items: [{ id: 1, year: 2006 }], total: 1 } })
    if (path === '/api/reports')
      return route.fulfill({ json: { items: [{ key: 'grid', title: 'Квалификация и старт' }] } })
    return route.fulfill({
      json: {
        columns: [
          { key: 'driver_name', label: 'Пилот' },
          { key: 'qualified', label: 'Квалификация' },
          { key: 'grid', label: 'Старт' },
          { key: 'gained', label: 'Отыграно' },
        ],
        items: [
          { driver_name: 'Tiago Monteiro', qualified: 19, grid: 0, gained: null },
          { driver_name: 'Пилот А', qualified: 2, grid: 2, gained: 0 },
          { driver_name: 'Пилот Б', qualified: 3, grid: null, gained: null },
        ],
        total: 3,
      },
    })
  })
  await page.goto('/reports?season_id=1&report=grid')
  await expect(page.getByRole('row', { name: 'Tiago Monteiro 19 Пит-лейн —' })).toBeVisible()
  await expect(page.getByRole('row', { name: 'Пилот А 2 2 0' })).toBeVisible()
  await expect(page.getByRole('row', { name: 'Пилот Б 3 Нет данных Нет данных' })).toBeVisible()
})

test('ссылки связывают карточки предшественника и преемника по именам', async ({ page }) => {
  const brawn = { id: 10, name: 'Brawn GP', predecessor_id: null }
  const mercedes = { id: 11, name: 'Mercedes', predecessor_id: 10, predecessor_name: 'Brawn GP' }
  await page.route('**/api/constructors**', (route) => {
    const path = new URL(route.request().url()).pathname
    if (path.endsWith('/10'))
      return route.fulfill({ json: { ...brawn, successors: [mercedes], history: [] } })
    if (path.endsWith('/11')) return route.fulfill({ json: { ...mercedes, successors: [], history: [] } })
    return route.fulfill({ json: { items: [mercedes], total: 1, limit: 20, offset: 0 } })
  })
  await page.goto('/catalog/constructors')
  await page.getByRole('link', { name: 'Brawn GP' }).click()
  await expect(page.getByRole('heading', { name: 'Brawn GP' })).toBeVisible()
  await page.getByRole('link', { name: 'Mercedes' }).click()
  await expect(page.getByRole('heading', { name: 'Mercedes' })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Brawn GP' })).toHaveAttribute(
    'href',
    '/catalog/constructors/10',
  )
})

test.describe('дата гонки', () => {
  test.use({ timezoneId: 'America/Los_Angeles' })

  test('календарь и карточка сохраняют день, форма позволяет очистить дату', async ({ page }) => {
    const season = { id: 1, name: 'Formula One 2026', year: 2026 }
    const circuit = { id: 1, name: 'Las Vegas Strip Circuit' }
    const vegas = {
      id: 1,
      number: 1,
      name: 'Las Vegas Grand Prix',
      year: 2026,
      season_id: 1,
      circuit_id: 1,
      circuit_name: circuit.name,
      race_date: '2026-11-22' as string | null,
      sessions: [],
    }
    const unknown = { ...vegas, id: 2, number: 2, name: 'Grand Prix', race_date: null }
    const collections: Record<string, object[]> = {
      '/api/seasons': [season],
      '/api/rounds': [vegas, unknown],
      '/api/circuits': [circuit],
    }
    await page.route('**/api/**', (route) => {
      const path = new URL(route.request().url()).pathname
      if (path === '/api/rounds/1') return route.fulfill({ json: vegas })
      if (path === '/api/auth/me')
        return route.fulfill({ json: { username: 'tester', csrf_token: 'fixture' } })
      if (path === '/api/admin/rounds/1' && route.request().method() === 'PATCH') {
        vegas.race_date = route.request().postDataJSON().race_date
        return route.fulfill({ json: vegas })
      }
      const items = collections[path] || []
      return route.fulfill({ json: { items, total: items.length, limit: 100, offset: 0 } })
    })
    await page.goto('/?season_id=1')
    const known = page.getByRole('link', { name: /Las Vegas Grand Prix/ })
    await expect(known.locator('time')).toHaveText(/22 ноября 2026/)
    await expect(page.getByRole('link', { name: /^02/ })).toContainText('Нет данных')
    await known.click()
    await expect(page.locator('time')).toHaveAttribute('datetime', '2026-11-22')
    await expect(page.locator('time')).toHaveText(/22 ноября 2026/)
    await page.goto('/admin')
    await page.getByRole('combobox', { name: 'Справочник', exact: true }).selectOption('rounds')
    await page.getByRole('button', { name: /Las Vegas Grand Prix/ }).click()
    const input = page.getByLabel('Дата гонки (UTC)', { exact: true })
    await expect(input).toHaveValue('2026-11-22')
    await input.fill('')
    await page.getByRole('button', { name: 'Сохранить', exact: true }).click()
    await expect(page.getByText('Изменения сохранены.')).toBeVisible()
    expect(vegas.race_date).toBeNull()
    await page.goto('/catalog/rounds/1')
    await expect(page.getByText('Дата гонки (UTC) Нет данных')).toBeVisible()
  })
})

test('каталог и история сохраняют контекст при возврате из карточки', async ({ page }) => {
  const pilot = { id: 8, name: 'Test Driver' }
  const history = Array.from({ length: 27 }, (_, i) => ({
    year: i ? 2025 : 2026, session_id: i + 1, round_id: 7, round_name: 'GP ' + i,
    kind: 'race', position: 1, status: 'finished', constructor_name: 'Team', constructor_id: 3,
  }))
  await page.route('**/api/**', (route) => {
    const path = new URL(route.request().url()).pathname
    if (path === '/api/drivers/8') return route.fulfill({ json: { ...pilot, history } })
    if (path === '/api/rounds/7') return route.fulfill({ json: { id: 7, name: 'Test GP', sessions: [] } })
    return route.fulfill({ json: { items: [pilot], total: 1, limit: 20, offset: 0 } })
  })
  await page.goto('/catalog/drivers?q=Driver&sort=name&order=desc')
  await page.getByRole('link', { name: pilot.name }).click()
  const season = page.getByRole('combobox', { name: 'Сезон' })
  await season.selectOption('2025')
  await expect(page.getByRole('columnheader', { name: 'Сезон' })).toHaveCount(0)
  await page.getByRole('button', { name: /Далее/ }).click()
  await page.getByRole('link', { name: 'GP 26' }).click()
  await expect(page.getByText('Протокол этапа')).toBeVisible()
  await page.goBack()
  await expect(season).toHaveValue('2025')
  await expect(page.locator('.pager')).toContainText('26–26 из 26')
  await page.getByRole('link', { name: /← Пилоты/ }).click()
  await expect(page.getByRole('searchbox')).toHaveValue('Driver')
  await expect(page.getByLabel('Сортировка')).toHaveValue('name-desc')
})

test('администратор различает заявки одной команды по сезону', async ({ page }) => {
  await page.route('**/api/**', (route) => {
    const path = new URL(route.request().url()).pathname
    if (path === '/api/auth/me') return route.fulfill({ json: { username: 'tester', csrf_token: 'fixture' } })
    const items = path === '/api/entries'
      ? [2025, 2026].map((year, id) => ({ id: id + 1, year, constructor_name: 'Ferrari' }))
      : []
    return route.fulfill({ json: { items, total: items.length, limit: 20, offset: 0 } })
  })
  await page.goto('/admin')
  await page.getByLabel('Справочник', { exact: true }).selectOption('entries')
  await expect(page.getByRole('button', { name: /2025 · Ferrari/ })).toBeVisible()
  await expect(page.getByRole('button', { name: /2026 · Ferrari/ })).toBeVisible()
})
