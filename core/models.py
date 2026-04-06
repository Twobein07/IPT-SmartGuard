from django.db import models

class BuildingType(models.TextChoices):
    RESIDENTIAL = 'RESIDENTIAL', 'Residential'
    COMMERCIAL = 'COMMERCIAL', 'Commercial'
    INSTITUTIONAL = 'INSTITUTIONAL', 'Institutional'

class Building(models.Model):
    name = models.CharField(max_length=100)
    building_type = models.CharField(max_length=20, choices=BuildingType.choices, default=BuildingType.RESIDENTIAL)
    address = models.CharField(max_length=200)
    floors = models.IntegerField(default=1)
    installed_date = models.DateField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} ({self.building_type})"

class Sensor(models.Model):
    SENSOR_TYPES = [
        ('CURRENT', 'Current Sensor'),
        ('VOLTAGE', 'Voltage Sensor'),
        ('POWER', 'Power Sensor'),
        ('COMBINED', 'Combined Sensor'),
    ]
    
    sensor_id = models.CharField(max_length=50, unique=True)
    sensor_type = models.CharField(max_length=20, choices=SENSOR_TYPES)
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='sensors')
    location = models.CharField(max_length=100, help_text="e.g., Main Panel, Kitchen, Server Room")
    is_active = models.BooleanField(default=True)
    installed_date = models.DateField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.sensor_id} - {self.building.name}"

class Appliance(models.Model):
    name = models.CharField(max_length=100)
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='appliances')
    rated_power = models.FloatField(help_text="Power in Watts")
    category = models.CharField(max_length=50, help_text="e.g., HVAC, Lighting, Equipment")
    
    def __str__(self):
        return f"{self.name} ({self.building.name})"

class EnergyReading(models.Model):
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name='readings')
    timestamp = models.DateTimeField()
    current_amps = models.FloatField()
    voltage_volts = models.FloatField()
    power_watts = models.FloatField()
    power_factor = models.FloatField(default=1.0)
    
    def __str__(self):
        return f"{self.sensor.sensor_id} - {self.timestamp}"

class Anomaly(models.Model):
    SEVERITY_LEVELS = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    ANOMALY_TYPES = [
        ('OVERLOAD', 'Overload'),
        ('VOLTAGE_SPIKE', 'Voltage Spike'),
        ('POWER_SPIKE', 'Power Spike'),
        ('POWER_FACTOR_DROP', 'Power Factor Drop'),
        ('UNUSUAL_CONSUMPTION', 'Unusual Consumption'),
    ]
    
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name='anomalies')
    timestamp = models.DateTimeField()
    anomaly_type = models.CharField(max_length=30, choices=ANOMALY_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    value_detected = models.FloatField(help_text="The anomalous value recorded")
    threshold_value = models.FloatField(help_text="The threshold that was exceeded")
    description = models.TextField()
    is_resolved = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.anomaly_type} - {self.sensor.sensor_id} - {self.severity}"

class Alert(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='alerts')
    anomaly = models.ForeignKey(Anomaly, on_delete=models.CASCADE, related_name='alerts')
    sent_at = models.DateTimeField(auto_now_add=True)
    acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Alert for {self.building.name} - {self.anomaly.get_anomaly_type_display()}"
