import { useState } from 'react';

const STATUS_LABELS = {
  OnTheRoad: 'На ходу',
  InRepair: 'В ремонте',
  Sold: 'Продана',
};

const DRIVETRAIN_LABELS = {
  Front: 'Передний',
  Rear: 'Задний',
  Awd: 'Полный',
};

const FUEL_LABELS = {
  Petrol: 'Бензин',
  Diesel: 'Дизель',
  Hybrid: 'Гибрид',
  Electric: 'Электро',
};

const TYPE_LABELS = {
  Car: 'Легковой автомобиль',
  Truck: 'Грузовой автомобиль',
  Motorcycle: 'Мотоцикл',
  Bus: 'Автобус',
  Other: 'Другое',
};

export { STATUS_LABELS, DRIVETRAIN_LABELS, FUEL_LABELS, TYPE_LABELS };

const EMPTY = {
  make: '',
  model: '',
  year: new Date().getFullYear(),
  vin: '',
  mileage: 0,
  status: 'OnTheRoad',
  type: 'Car',
  category: 'B',
  drivetrain: 'Front',
  fuelType: 'Petrol',
  engineVolumeCc: '',
  powerHp: '',
  engineModel: '',
  engineNumber: '',
  chassisNumber: '',
  bodyNumber: '',
  bodyColor: '',
  maxMassKg: '',
  curbWeightKg: '',
  manufactureCountry: '',
  exportCountry: '',
  euroClass: '',
};

const OPTIONAL_TEXT = [
  'engineModel', 'engineNumber', 'chassisNumber', 'bodyNumber', 'bodyColor',
  'manufactureCountry', 'exportCountry',
];
const OPTIONAL_NUM = ['engineVolumeCc', 'powerHp', 'maxMassKg', 'curbWeightKg', 'euroClass'];

export default function CarForm({ initial, onSubmit, onCancel, error }) {
  const [form, setForm] = useState(
    initial ? { ...EMPTY, ...initial } : EMPTY
  );

  const set = (field) => (e) => {
    const value = e.target.value;
    setForm((f) => ({ ...f, [field]: value }));
  };

  const isElectric = form.fuelType === 'Electric';
  const isMoto = form.type === 'Motorcycle';

  const handleSubmit = (e) => {
    e.preventDefault();
    const payload = { ...form };
    payload.year = Number(form.year);
    payload.mileage = Number(form.mileage);
    payload.vin = form.vin.toUpperCase();
    // Пустые строки необязательных полей превращаем в null
    for (const f of OPTIONAL_TEXT) payload[f] = form[f] === '' ? null : form[f];
    for (const f of OPTIONAL_NUM) payload[f] = form[f] === '' || form[f] === null ? null : Number(form[f]);
    // У электромобиля нет объёма ДВС
    if (isElectric) payload.engineVolumeCc = null;
    onSubmit(payload);
  };

  return (
    <form className="card form" onSubmit={handleSubmit}>
      <h3>{initial ? 'Редактирование' : 'Новое транспортное средство'}</h3>

      {error && <div className="error">{error}</div>}

      <fieldset>
        <legend>Основное</legend>
        <div className="grid">
          <label>
            Марка *
            <input value={form.make} onChange={set('make')} required maxLength={50} />
          </label>
          <label>
            Модель *
            <input value={form.model} onChange={set('model')} required maxLength={50} />
          </label>
          <label>
            Год выпуска *
            <input type="number" value={form.year} onChange={set('year')} required
                   min={1900} max={new Date().getFullYear()} />
          </label>
          <label>
            VIN (17 символов) *
            <input value={form.vin} onChange={set('vin')} required minLength={17} maxLength={17}
                   pattern="[A-HJ-NPR-Za-hj-npr-z0-9]{17}"
                   title="17 символов; буквы I, O, Q не допускаются" className="mono" />
          </label>
          <label>
            Пробег, км *
            <input type="number" value={form.mileage} onChange={set('mileage')} required min={0} />
          </label>
          <label>
            Статус
            <select value={form.status} onChange={set('status')}>
              {Object.entries(STATUS_LABELS).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
          </label>
          <label>
            Тип ТС
            <select value={form.type} onChange={set('type')}>
              {Object.entries(TYPE_LABELS).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
          </label>
          <label>
            Категория ТС
            <select value={form.category} onChange={set('category')}>
              {['A', 'B', 'C', 'D', 'E'].map((c) => <option key={c}>{c}</option>)}
            </select>
          </label>
        </div>
      </fieldset>

      <fieldset>
        <legend>Двигатель</legend>
        <div className="grid">
          <label>
            Тип двигателя
            <select value={form.fuelType} onChange={set('fuelType')}>
              {Object.entries(FUEL_LABELS).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
          </label>
          <label>
            Привод
            <select value={form.drivetrain} onChange={set('drivetrain')}>
              {Object.entries(DRIVETRAIN_LABELS).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
          </label>
          <label>
            Объём двигателя, см³
            <input type="number" min="50" max="30000"
                   value={isElectric ? '' : form.engineVolumeCc ?? ''}
                   onChange={set('engineVolumeCc')} disabled={isElectric}
                   title={isElectric ? 'У электромобиля нет объёма ДВС' : undefined} />
          </label>
          <label>
            Мощность, л.с.
            <input type="number" min="1" max="2000" value={form.powerHp ?? ''} onChange={set('powerHp')} />
          </label>
          <label>
            Модель двигателя
            <input value={form.engineModel ?? ''} onChange={set('engineModel')} maxLength={100} />
          </label>
          <label>
            Номер двигателя
            <input value={form.engineNumber ?? ''} onChange={set('engineNumber')} maxLength={100} />
          </label>
        </div>
      </fieldset>

      <fieldset>
        <legend>Кузов и номера</legend>
        <div className="grid">
          <label>
            {isMoto ? 'Номер рамы' : 'Шасси / рама'}
            <input value={form.chassisNumber ?? ''} onChange={set('chassisNumber')} maxLength={100} />
          </label>
          <label>
            Кузов
            <input value={form.bodyNumber ?? ''} onChange={set('bodyNumber')} maxLength={100} />
          </label>
          <label>
            Цвет кузова
            <input value={form.bodyColor ?? ''} onChange={set('bodyColor')} maxLength={50} />
          </label>
        </div>
      </fieldset>

      <fieldset>
        <legend>Масса и происхождение</legend>
        <div className="grid">
          <label>
            Разрешённая максимальная масса, кг
            <input type="number" min="1" max="100000" value={form.maxMassKg ?? ''} onChange={set('maxMassKg')} />
          </label>
          <label>
            Масса без нагрузки, кг
            <input type="number" min="1" max="100000" value={form.curbWeightKg ?? ''} onChange={set('curbWeightKg')} />
          </label>
          <label>
            Страна-изготовитель
            <input value={form.manufactureCountry ?? ''} onChange={set('manufactureCountry')} maxLength={50} />
          </label>
          <label>
            Страна вывоза
            <input value={form.exportCountry ?? ''} onChange={set('exportCountry')} maxLength={50} />
          </label>
          <label>
            Экологический класс
            <select value={form.euroClass ?? ''} onChange={set('euroClass')}>
              <option value="">—</option>
              {[1, 2, 3, 4, 5, 6].map((n) => <option key={n} value={n}>Евро-{n}</option>)}
            </select>
          </label>
        </div>
      </fieldset>

      <div className="actions">
        <button type="submit" className="primary">{initial ? 'Сохранить' : 'Добавить'}</button>
        <button type="button" onClick={onCancel}>Отмена</button>
      </div>
    </form>
  );
}
