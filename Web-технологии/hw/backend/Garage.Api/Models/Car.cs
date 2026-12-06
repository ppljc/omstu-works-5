using System.ComponentModel.DataAnnotations;

namespace Garage.Api.Models;

public enum CarStatus
{
    OnTheRoad = 0,   // На ходу
    InRepair = 1,    // В ремонте
    Sold = 2         // Продана
}

public enum Drivetrain
{
    Front = 0,   // Передний привод
    Rear = 1,    // Задний привод
    Awd = 2      // Полный привод
}

public enum FuelType
{
    Petrol = 0,   // Бензин
    Diesel = 1,   // Дизель
    Hybrid = 2,   // Гибрид
    Electric = 3  // Электро
}

public enum VehicleType
{
    Car = 0,        // Легковой автомобиль
    Truck = 1,      // Грузовой автомобиль
    Motorcycle = 2, // Мотоцикл
    Bus = 3,        // Автобус
    Other = 4       // Другое
}

public class Car
{
    public int Id { get; set; }

    [Required(ErrorMessage = "Марка обязательна")]
    [MaxLength(50)]
    public string Make { get; set; } = string.Empty;

    [Required(ErrorMessage = "Модель обязательна")]
    [MaxLength(50)]
    public string Model { get; set; } = string.Empty;

    [Range(1900, 2100, ErrorMessage = "Год выпуска должен быть в диапазоне 1900–2100")]
    public int Year { get; set; }

    [RegularExpression(@"^[A-HJ-NPR-Z0-9]{17}$", ErrorMessage = "VIN должен состоять из 17 символов (без I, O, Q)")]
    public string Vin { get; set; } = string.Empty;

    [Range(0, 2_000_000, ErrorMessage = "Пробег не может быть отрицательным")]
    public int Mileage { get; set; }

    public CarStatus Status { get; set; } = CarStatus.OnTheRoad;

    // Тип транспортного средства и категория прав (A/B/C/D/E)
    public VehicleType Type { get; set; } = VehicleType.Car;

    [MaxLength(5)]
    public string Category { get; set; } = "B";

    public Drivetrain Drivetrain { get; set; } = Drivetrain.Front;

    // Тип двигателя (бензин/дизель/гибрид/электро)
    public FuelType FuelType { get; set; } = FuelType.Petrol;

    // Рабочий объём двигателя, куб. см. Для электромобилей не задаётся (null).
    [Range(50, 30000, ErrorMessage = "Объём двигателя должен быть в диапазоне 50–30000 см³")]
    public int? EngineVolumeCc { get; set; }

    // Мощность, л.с.
    [Range(1, 2000, ErrorMessage = "Мощность должна быть в диапазоне 1–2000 л.с.")]
    public int? PowerHp { get; set; }

    [MaxLength(100)]
    public string? EngineModel { get; set; }

    [MaxLength(100)]
    public string? EngineNumber { get; set; }

    [MaxLength(100)]
    public string? ChassisNumber { get; set; }  // Шасси / рама

    [MaxLength(100)]
    public string? BodyNumber { get; set; }     // Кузов

    [MaxLength(50)]
    public string? BodyColor { get; set; }      // Цвет кузова

    // Разрешённая максимальная масса, кг
    [Range(1, 100_000, ErrorMessage = "Максимальная масса должна быть положительной")]
    public int? MaxMassKg { get; set; }

    // Масса без нагрузки (снаряжённая масса), кг
    [Range(1, 100_000, ErrorMessage = "Масса без нагрузки должна быть положительной")]
    public int? CurbWeightKg { get; set; }

    [MaxLength(50)]
    public string? ManufactureCountry { get; set; }  // Страна-изготовитель

    [MaxLength(50)]
    public string? ExportCountry { get; set; }       // Страна вывоза

    // Одобрение типа ТС — экологический класс Евро
    [Range(1, 6, ErrorMessage = "Экологический класс: Евро-1 … Евро-6")]
    public int? EuroClass { get; set; }

    public List<ServiceRecord> ServiceRecords { get; set; } = new();
    public List<CarPhoto> Photos { get; set; } = new();
}
