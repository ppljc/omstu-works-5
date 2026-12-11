import { STATUS_LABELS } from './CarForm.jsx';

const STATUS_CLASS = {
  OnTheRoad: 'badge ok',
  InRepair: 'badge warn',
  Sold: 'badge muted',
};

export default function CarList({
  cars, selectedId, onSelect, loading, loaded, error, onRetry, filtered,
}) {
  if (loading && !loaded) {
    return <p className="list-state" role="status">Загружаем гараж…</p>;
  }

  if (error) {
    return (
      <div className="list-state error-state" role="alert">
        <strong>Не удалось загрузить список</strong>
        <p>{error}</p>
        <button onClick={onRetry}>Повторить</button>
      </div>
    );
  }

  if (cars.length === 0) {
    return (
      <div className="list-state">
        <strong>{filtered ? 'Ничего не найдено' : 'Гараж пока пуст'}</strong>
        <p>{filtered ? 'Измените запрос или сбросьте фильтры.' : 'Добавьте первое транспортное средство кнопкой выше.'}</p>
      </div>
    );
  }

  return (
    <>
      {loading && <p className="list-loading" role="status">Обновляем список…</p>}
      <ul className="car-list">
        {cars.map((car) => (
          <li key={car.id} className={car.id === selectedId ? 'car-item selected' : 'car-item'}>
            <button
              type="button"
              className="car-select"
              onClick={() => onSelect(car.id)}
              aria-pressed={car.id === selectedId}
            >
              <span className="car-title">
                {car.photos?.length > 0 ? (
                  <img className="thumb" src={`/uploads/${car.photos[0].fileName}`} alt="" />
                ) : (
                  <span className="thumb placeholder" aria-hidden="true">ТС</span>
                )}
                <strong>{car.make} {car.model}</strong>
                <span className={STATUS_CLASS[car.status] ?? 'badge'}>
                  {STATUS_LABELS[car.status] ?? car.status}
                </span>
              </span>
              <span className="car-meta">
                {car.year} г. · {car.mileage.toLocaleString('ru-RU')} км
              </span>
            </button>
          </li>
        ))}
      </ul>
    </>
  );
}
