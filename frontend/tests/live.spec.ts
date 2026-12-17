import { expect, test, type Page } from '@playwright/test'

// This suite writes a published round and an audit trail. Run against a dedicated demo database.
test.skip(process.env.E2E_LIVE_DEMO !== '1', 'Для записи в отдельную тестовую БД задайте E2E_LIVE_DEMO=1')
async function admin(page: Page) {
  await page.goto('/admin')
  await page.getByLabel('Имя пользователя').fill(process.env.E2E_ADMIN_USER!)
  await page.getByLabel('Пароль').fill(process.env.E2E_ADMIN_PASSWORD!)
  await page.getByRole('button', { name: 'Войти' }).click()
  await expect(page.getByRole('button', { name: 'Выйти' })).toBeVisible()
}

test('публичный календарь, квалификация, карточки, зачёт, отчёт и викторина', async ({ page }) => {
  const { items: seasons } = await (
    await page.request.get('/api/seasons?q=' + encodeURIComponent('Демонстрационный'))
  ).json()
  await page.goto('/?season_id=' + seasons[0].id)
  await page.getByRole('link', { name: /North Harbour Grand Prix/ }).click()
  await page.getByRole('button', { name: 'Квалификация' }).click()
  await expect(page.getByRole('cell', { name: '1:18.102' })).toBeVisible()
  await expect(page.getByRole('cell', { name: 'Нет данных' }).first()).toBeVisible()
  await page.getByRole('link', { name: 'Leon Hart' }).click()
  await expect(page.getByRole('heading', { name: 'История выступлений' })).toBeVisible()
  await expect(page.getByRole('cell', { name: 'Nova Racing' }).first()).toBeVisible()
  const history = page.getByRole('table', { name: 'История выступлений' })
  await expect(history.getByRole('columnheader')).toHaveText([
    'Сезон', 'Гран-при', 'Сессия', 'Команда', 'Результат',
  ])
  const qualifying = history.getByRole('row').filter({ hasText: 'Квалификация' }).first()
  await expect(qualifying.getByRole('cell').last()).toHaveText('1')
  await qualifying.getByRole('link', { name: /North Harbour/ }).click()
  await expect(page.getByRole('button', { name: 'Квалификация' })).toHaveAttribute('aria-pressed', 'true')
  await page.goto('/standings?season_id=' + seasons[0].id)
  await page.getByRole('button', { name: 'Кубок конструкторов' }).click()
  await page.getByRole('link', { name: 'Nova Racing' }).click()
  await expect(page.getByRole('heading', { name: 'Nova Racing' })).toBeVisible()
  await expect(history.getByRole('columnheader')).toHaveText([
    'Сезон', 'Гран-при', 'Сессия', 'Пилот', 'Результат',
  ])
  await page.goto('/reports?season_id=' + seasons[0].id + '&report=careers')
  await expect(page.getByText(/Обновлено/)).toBeVisible()
  await page.getByRole('link', { name: 'Grill the Grid' }).click()
  await page.getByRole('button', { name: 'Начать игру' }).click()
  await page.locator('.answers button').first().click()
  await expect(page.getByRole('button', { name: 'Следующий вопрос' })).toBeVisible()
})

test('справочник и повторный импорт сохраняют правку до принятия источника', async ({ page }) => {
  await admin(page)
  const name = 'E2E Pilot ' + Date.now()
  await page.getByLabel('Имя пилота').fill(name)
  await page.getByRole('button', { name: 'Создать запись' }).click()
  await expect(page.getByText('Изменения сохранены.')).toBeVisible()
  await page.getByLabel('Поиск по справочнику').fill(name)
  await page.getByRole('button', { name: new RegExp(name) }).click()
  page.once('dialog', (dialog) => dialog.accept())
  await page.getByRole('button', { name: 'Удалить', exact: true }).click()
  await expect(page.getByText('Запись удалена.')).toBeVisible()
  await page.getByLabel('Поиск по справочнику').fill('Iris Vale')
  await page.getByRole('button', { name: /Iris Vale/ }).click()
  const edit = 'E2E ' + Date.now()
  await page.getByLabel('Гражданство').fill(edit)
  await page.getByRole('button', { name: 'Сохранить', exact: true }).click()
  await expect(page.getByText('Изменения сохранены.')).toBeVisible()
  await page.getByRole('button', { name: 'Импорт', exact: true }).click()
  await page.getByRole('button', { name: 'Загрузить демо-пакет' }).click()
  const conflict = page.getByRole('row').filter({ hasText: edit })
  await expect(conflict).toContainText('British')
  await conflict.getByRole('button', { name: 'Принять источник' }).click()
  await expect(page.getByText('Решение сохранено.')).toBeVisible()
  await page.getByLabel('Статус').selectOption('accepted')
  await expect(page.getByRole('row').filter({ hasText: edit })).toContainText('Принят источник')
})

test('пустой протокол, ввод, утверждение, исправление и дисквалификация', async ({ page }) => {
  await admin(page)
  const me = await (await page.request.get('/api/auth/me')).json()
  const headers = { 'X-CSRF-Token': me.csrf_token }
  const { items: seasons } = await (
    await page.request.get('/api/seasons?q=' + encodeURIComponent('Демонстрационный'))
  ).json()
  const { items: rounds } = await (
    await page.request.get('/api/rounds?season_id=' + seasons[0].id + '&sort=number&order=desc&limit=1')
  ).json()
  const name = 'Browser GP ' + Date.now()
  const roundResponse = await page.request.post('/api/admin/rounds', {
    headers,
    data: {
      name,
      season_id: seasons[0].id,
      circuit_id: rounds[0].circuit_id,
      number: rounds[0].number + 1,
    },
  })
  expect(roundResponse.status()).toBe(201)
  const round = await roundResponse.json()
  const sessionResponse = await page.request.post('/api/admin/sessions', {
    headers,
    data: { round_id: round.id, kind: 'race' },
  })
  expect(sessionResponse.status()).toBe(201)
  await page.getByRole('button', { name: 'Протоколы', exact: true }).click()
  await page.getByLabel('Этап', { exact: true }).selectOption(String(round.id))
  await page.getByRole('button', { name: 'Утвердить протокол' }).click()
  await expect(page.getByRole('alert')).toBeVisible()
  await page.getByRole('searchbox', { name: 'Поиск — Пилот', exact: true }).fill('Iris Vale')
  await page.getByRole('combobox', { name: 'Пилот', exact: true }).selectOption({ label: 'Iris Vale' })
  await page
    .getByRole('combobox', { name: 'Заявка команды', exact: true })
    .selectOption({ label: 'Nova Racing' })
  await page.getByLabel('Позиция', { exact: true }).fill('1')
  await page.getByLabel('Стартовая позиция').fill('1')
  await page.getByLabel('Старт с пит-лейна').check()
  await expect(page.getByLabel('Стартовая позиция')).toBeDisabled()
  await page.getByLabel('Статус', { exact: true }).selectOption('finished')
  await page.getByLabel('Быстрый круг', { exact: true }).selectOption('true')
  await page.getByRole('button', { name: 'Сохранить результат' }).click()
  await expect(page.getByText('Результат сохранён.')).toBeVisible()
  await expect(page.getByRole('cell', { name: 'Пит-лейн' })).toBeVisible()
  await page.getByRole('button', { name: 'Утвердить протокол' }).click()
  await expect(page.getByText('Протокол утверждён. Очки пересчитаны.')).toBeVisible()
  await expect(page.locator('td.points')).toHaveText(/26\s*\(25\)/)
  await page.getByRole('button', { name: 'Выбрать', exact: true }).click()
  await expect(page.getByLabel('Старт с пит-лейна')).toBeChecked()
  await expect(page.getByLabel('Стартовая позиция')).toHaveValue('')
  await page.getByLabel('Старт с пит-лейна').uncheck()
  await page.getByLabel('Стартовая позиция').fill('1')
  await page.getByLabel('Быстрый круг', { exact: true }).selectOption('false')
  await page.getByRole('button', { name: 'Опубликовать исправление' }).click()
  await expect(page.locator('td.points')).toHaveText(/25\s*\(25\)/)
  await expect(page.getByRole('cell', { name: 'Пит-лейн' })).toHaveCount(0)
  await page.getByRole('button', { name: 'Выбрать', exact: true }).click()
  page.once('dialog', (dialog) => dialog.accept())
  await page.getByRole('button', { name: 'Дисквалифицировать' }).click()
  await expect(page.locator('td.points')).toHaveText(/0\s*\(0\)/)
  await page.getByRole('button', { name: 'Аудит', exact: true }).click()
  await expect(
    page.getByRole('cell', { name: process.env.E2E_ADMIN_USER, exact: true }).first(),
  ).toBeVisible()
  await page.getByRole('button', { name: 'Обновить статистику' }).click()
  await expect(page.getByText('Карьерная статистика обновлена.')).toBeVisible()
  await page.getByRole('button', { name: 'Выйти' }).click()
  await expect(page.getByRole('heading', { name: 'Вход администратора' })).toBeVisible()
})
