import { useCallback, useEffect, useState } from 'react';
import { api } from './api.js';
import CarList from './components/CarList.jsx';
import CarForm from './components/CarForm.jsx';
import ServiceHistory from './components/ServiceHistory.jsx';
import ExpensesChart from './components/ExpensesChart.jsx';
import CarPhotos from './components/CarPhotos.jsx';
import { STATUS_LABELS, DRIVETRAIN_LABELS, FUEL_LABELS, TYPE_LABELS } from './components/CarForm.jsx';

export default function App() {
  const [cars, setCars] = useState([]);
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('');
  const [type, setType] = useState('');
  const [selectedId, setSelectedId] = useState(null);
  const [services, setServices] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState('');
  const [formError, setFormError] = useState('');
  const [carsError, setCarsError] = useState('');
  const [loadingCars, setLoadingCars] = useState(true);
  const [hasLoadedCars, setHasLoadedCars] = useState(false);
  const [notice, setNotice] = useState('');

  const flash = (msg) => {
    setNotice(msg);
    setTimeout(() => setNotice(''), 3000);
  };

  const loadCars = useCallback(async () => {
    setLoadingCars(true);
    try {
      setCars(await api.getCars({ search, status, type }));
      setCarsError('');
      setHasLoadedCars(true);
    } catch (err) {
      setCarsError(err.message);
    } finally {
      setLoadingCars(false);
    }
  }, [search, status, type]);

  const loadServices = useCallback(async () => {
    if (!selectedId) return;
    try {
      setServices(await api.getServices(selectedId));
    } catch (err) {
      setError(err.message);
    }
  }, [selectedId]);

  // Не отправляем запрос на каждый символ: ждём паузу во вводе.
  useEffect(() => {
    const timer = setTimeout(loadCars, 300);
    return () => clearTimeout(timer);
  }, [loadCars]);

  useEffect(() => { loadServices(); }, [loadServices]);

  const selectedCar = cars.find((c) => c.id === selectedId) ?? null;

  // Если выбранное ТС не проходит текущий фильтр, скрываем и его детали.
  useEffect(() => {
    if (hasLoadedCars && selectedId && !selectedCar) {
      setSelectedId(null);
      setServices([]);
    }
  }, [cars, hasLoadedCars, selectedId, selectedCar]);

  const openCreate = () => {
    setEditing(null);
    setFormError('');
    setShowForm(true);
  };

  const openEdit = (car) => {
    setEditing(car);
    setFormError('');
    setShowForm(true);
  };

  const closeForm = () => {
    setShowForm(false);
    setEditing(null);
    setFormError('');
  };

  const handleCreateOrUpdate = async (car) => {
    try {
      setFormError('');
      if (editing) {
        await api.updateCar({ ...car, id: editing.id });
        flash('Транспортное средство обновлено');
      } else {
        const created = await api.createCar(car);
        setSelectedId(created.id);
        flash('Транспортное средство добавлено');
      }
      closeForm();
      await loadCars();
    } catch (err) {
      setFormError(err.message);
    }
  };

  const handleDelete = async (id) => {
    const car = cars.find((c) => c.id === id);
    if (!window.confirm(`Удалить ${car?.make} ${car?.model}? Вся история обслуживания будет удалена.`)) return;
    try {
      await api.deleteCar(id);
      if (selectedId === id) setSelectedId(null);
      flash('Транспортное средство удалено');
      await loadCars();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand-mark">
          <img src="/favicon.svg" alt="Гараж" />
        </div>
        <div>
          <h1>Гараж</h1>
          <p>Транспорт, обслуживание и расходы — в одном месте</p>
        </div>
      </header>

      {notice && <div className="notice" role="status">{notice}</div>}
      {error && (
        <div className="error" role="alert">
          <span>{error}</span>
          <button type="button" className="error-close" onClick={() => setError('')}>Закрыть</button>
        </div>
      )}

      <main className="layout">
        <aside className="sidebar">
          <section className="filters" aria-label="Поиск и фильтры">
            <input
              aria-label="Поиск по марке, модели или VIN"
              placeholder="Марка, модель или VIN"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <div className="filter-row">
              <select aria-label="Фильтр по статусу" value={status} onChange={(e) => setStatus(e.target.value)}>
                <option value="">Все статусы</option>
                {Object.entries(STATUS_LABELS).map(([value, label]) => (
                  <option key={value} value={value}>{label}</option>
                ))}
              </select>
              <select aria-label="Фильтр по типу ТС" value={type} onChange={(e) => setType(e.target.value)}>
                <option value="">Все типы</option>
                {Object.entries(TYPE_LABELS).map(([value, label]) => (
                  <option key={value} value={value}>{label}</option>
                ))}
              </select>
            </div>
            <button className="primary add-button" onClick={showForm && !editing ? closeForm : openCreate}>
              {showForm && !editing ? 'Закрыть форму' : '+ Добавить ТС'}
            </button>
          </section>

          <CarList
            cars={cars}
            selectedId={selectedId}
            onSelect={(id) => { setSelectedId(id); setShowForm(false); }}
            loading={loadingCars}
            loaded={hasLoadedCars}
            error={carsError}
            onRetry={loadCars}
            filtered={Boolean(search || status || type)}
          />
        </aside>

        <section className="content">
          {showForm ? (
            <CarForm
              key={editing?.id ?? 'new'}
              initial={editing}
              error={formError}
              onSubmit={handleCreateOrUpdate}
              onCancel={closeForm}
            />
          ) : !selectedCar ? (
            <section className="empty-state">
              <span className="empty-state-icon" aria-hidden="true">↖</span>
              <h2>Выберите транспортное средство</h2>
              <p>Здесь появятся характеристики, фотографии, история обслуживания и расходы.</p>
              <button className="primary" onClick={openCreate}>Добавить первое ТС</button>
            </section>
          ) : (
            <>
              <section className="card car-detail">
                <div className="section-header">
                  <div>
                    <span className="eyebrow">{TYPE_LABELS[selectedCar.type]}</span>
                    <h2>{selectedCar.make} {selectedCar.model}</h2>
                  </div>
                  <div className="detail-actions">
                    <button onClick={() => openEdit(selectedCar)}>Редактировать</button>
                    <button className="danger" onClick={() => handleDelete(selectedCar.id)}>Удалить</button>
                  </div>
                </div>
                <dl className="props">
                  {[
                    ['Категория', selectedCar.category],
                    ['Год выпуска', selectedCar.year],
                    ['VIN', selectedCar.vin],
                    ['Пробег', `${selectedCar.mileage.toLocaleString('ru-RU')} км`],
                    ['Статус', STATUS_LABELS[selectedCar.status]],
                    ['Привод', DRIVETRAIN_LABELS[selectedCar.drivetrain]],
                    ['Тип двигателя', FUEL_LABELS[selectedCar.fuelType]],
                    ['Объём двигателя', selectedCar.engineVolumeCc != null ? `${selectedCar.engineVolumeCc} см³` : null],
                    ['Мощность', selectedCar.powerHp != null ? `${selectedCar.powerHp} л.с.` : null],
                    ['Модель двигателя', selectedCar.engineModel],
                    ['Номер двигателя', selectedCar.engineNumber],
                    ['Шасси / рама', selectedCar.chassisNumber],
                    ['Кузов', selectedCar.bodyNumber],
                    ['Цвет кузова', selectedCar.bodyColor],
                    ['Максимальная масса', selectedCar.maxMassKg != null ? `${selectedCar.maxMassKg} кг` : null],
                    ['Масса без нагрузки', selectedCar.curbWeightKg != null ? `${selectedCar.curbWeightKg} кг` : null],
                    ['Страна-изготовитель', selectedCar.manufactureCountry],
                    ['Страна вывоза', selectedCar.exportCountry],
                    ['Экологический класс', selectedCar.euroClass != null ? `Евро-${selectedCar.euroClass}` : null],
                  ].map(([label, value]) => (
                    <div key={label}><dt>{label}</dt><dd>{value ?? '—'}</dd></div>
                  ))}
                </dl>
              </section>

              <CarPhotos carId={selectedId} onChanged={loadCars} onError={setError} />
              <ServiceHistory
                carId={selectedId}
                records={services}
                onChanged={loadServices}
                onError={setError}
              />
            </>
          )}

          {!showForm && <ExpensesChart carId={selectedId} onError={setError} />}
        </section>
      </main>
    </div>
  );
}
