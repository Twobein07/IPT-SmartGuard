from django.core.management.base import BaseCommand
from core.models import Building, Sensor, EnergyReading, Anomaly, Appliance, Alert
from django.utils import timezone
from datetime import timedelta
import random

class Command(BaseCommand):
    help = 'Populate database with SmartGuard IoT simulated data'

    def handle(self, *args, **options):
        self.stdout.write('Clearing existing data...')
        EnergyReading.objects.all().delete()
        Anomaly.objects.all().delete()
        Alert.objects.all().delete()
        Sensor.objects.all().delete()
        Appliance.objects.all().delete()
        Building.objects.all().delete()
        
        self.stdout.write('Creating buildings...')
        buildings_data = [
            {'name': 'Sunset Residence', 'building_type': 'RESIDENTIAL', 'address': '123 Sunset Blvd, Manila', 'floors': 2},
            {'name': 'TechHub Office', 'building_type': 'COMMERCIAL', 'address': '456 Business Park, Makati', 'floors': 5},
            {'name': 'Green Valley School', 'building_type': 'INSTITUTIONAL', 'address': '789 Education Lane, QC', 'floors': 3},
            {'name': 'Riverside Apartment', 'building_type': 'RESIDENTIAL', 'address': '321 River Rd, Manila', 'floors': 4},
            {'name': 'Metro Medical Center', 'building_type': 'INSTITUTIONAL', 'address': '555 Health Ave, Makati', 'floors': 6},
        ]
        
        buildings = []
        for bd in buildings_data:
            b = Building.objects.create(**bd)
            buildings.append(b)
            self.create_appliances(b)
        
        self.stdout.write('Creating sensors...')
        sensor_configs = [
            {'type': 'COMBINED', 'locations': ['Main Panel', 'Kitchen', 'Living Room']},
            {'type': 'CURRENT', 'locations': ['Aircon Unit', 'Water Heater', 'EV Charger']},
            {'type': 'POWER', 'locations': ['Server Room', 'Office Section A', 'Laboratory']},
            {'type': 'VOLTAGE', 'locations': ['Main Incoming', 'Sub Panel 1', 'Sub Panel 2']},
            {'type': 'COMBINED', 'locations': ['Main Electrical', 'Computer Lab', 'Library']},
        ]
        
        all_sensors = []
        for idx, config in enumerate(sensor_configs):
            building = buildings[idx % len(buildings)]
            for loc in config['locations']:
                sensor = Sensor.objects.create(
                    sensor_id=f"SG-{building.name[:3].upper()}-{random.randint(1000,9999)}",
                    sensor_type=config['type'],
                    building=building,
                    location=loc,
                    is_active=True
                )
                all_sensors.append(sensor)
                self.stdout.write(f'Created sensor {sensor.sensor_id}')
        
        self.stdout.write('Creating energy readings (this may take a while)...')
        base_time = timezone.now() - timedelta(days=30)
        
        for sensor in all_sensors:
            self.create_energy_readings(sensor, base_time)
        
        self.stdout.write('Creating anomalies...')
        self.create_anomalies(all_sensors, buildings)
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created:'))
        self.stdout.write(f'  - {len(buildings)} buildings')
        self.stdout.write(f'  - {len(all_sensors)} sensors')
        self.stdout.write(f'  - {EnergyReading.objects.count()} energy readings')
        self.stdout.write(f'  - {Anomaly.objects.count()} anomalies')
        self.stdout.write(f'  - {Appliance.objects.count()} appliances')
        self.stdout.write(f'  - {Alert.objects.count()} alerts')

    def create_appliances(self, building):
        appliance_pool = [
            {'name': 'Air Conditioning Unit', 'rated_power': 3500, 'category': 'HVAC'},
            {'name': 'Electric Water Heater', 'rated_power': 5500, 'category': 'HVAC'},
            {'name': 'Refrigerator', 'rated_power': 150, 'category': 'Appliances'},
            {'name': 'Washing Machine', 'rated_power': 500, 'category': 'Appliances'},
            {'name': 'LED Lighting', 'rated_power': 60, 'category': 'Lighting'},
            {'name': 'Desktop Computer', 'rated_power': 300, 'category': 'Electronics'},
            {'name': 'Server Rack', 'rated_power': 2000, 'category': 'IT Equipment'},
            {'name': 'Microwave Oven', 'rated_power': 1200, 'category': 'Appliances'},
            {'name': 'Industrial Fan', 'rated_power': 750, 'category': 'HVAC'},
            {'name': 'Projector', 'rated_power': 350, 'category': 'AV Equipment'},
            {'name': 'Laboratory Equipment', 'rated_power': 1800, 'category': 'Medical'},
            {'name': 'EV Charging Station', 'rated_power': 7200, 'category': 'EV'},
            {'name': 'Kitchen Exhaust', 'rated_power': 250, 'category': 'Kitchen'},
            {'name': 'Security System', 'rated_power': 100, 'category': 'Security'},
            {'name': 'Printer/Photocopier', 'rated_power': 800, 'category': 'Office'},
        ]
        
        num_appliances = random.randint(5, 10)
        selected = random.sample(appliance_pool, num_appliances)
        
        for app in selected:
            Appliance.objects.create(
                building=building,
                name=app['name'],
                rated_power=app['rated_power'],
                category=app['category']
            )

    def create_energy_readings(self, sensor, base_time):
        readings_count = 100
        
        if sensor.sensor_type in ['COMBINED', 'POWER']:
            base_power = random.uniform(500, 3000)
        elif sensor.sensor_type == 'CURRENT':
            base_power = random.uniform(1000, 5000)
        else:
            base_power = random.uniform(200, 1500)
        
        for i in range(readings_count):
            timestamp = base_time + timedelta(hours=i)
            
            hour = timestamp.hour
            if 8 <= hour <= 18:
                multiplier = random.uniform(1.2, 1.8)
            elif 6 <= hour <= 22:
                multiplier = random.uniform(0.8, 1.2)
            else:
                multiplier = random.uniform(0.3, 0.6)
            
            power_watts = base_power * multiplier + random.uniform(-100, 100)
            power_watts = max(50, power_watts)
            
            voltage_volts = random.uniform(215, 245) if sensor.sensor_type in ['VOLTAGE', 'COMBINED'] else 220
            current_amps = power_watts / voltage_volts if voltage_volts > 0 else 0
            power_factor = random.uniform(0.75, 0.98)
            
            EnergyReading.objects.create(
                sensor=sensor,
                timestamp=timestamp,
                current_amps=round(current_amps, 2),
                voltage_volts=round(voltage_volts, 2),
                power_watts=round(power_watts, 2),
                power_factor=round(power_factor, 3)
            )

    def create_anomalies(self, sensors, buildings):
        anomaly_types = [
            ('OVERLOAD', 'HIGH', 'Power', 5000, 4000),
            ('VOLTAGE_SPIKE', 'MEDIUM', 'Voltage', 260, 240),
            ('POWER_SPIKE', 'CRITICAL', 'Power', 7000, 5000),
            ('POWER_FACTOR_DROP', 'LOW', 'Power Factor', 0.5, 0.7),
            ('UNUSUAL_CONSUMPTION', 'MEDIUM', 'Power', 4500, 3000),
        ]
        
        created = 0
        target = 15
        
        for building in buildings:
            building_sensors = [s for s in sensors if s.building_id == building.id]
            
            if building.building_type == 'RESIDENTIAL':
                anomaly_weights = [0.4, 0.2, 0.1, 0.2, 0.1]
            elif building.building_type == 'COMMERCIAL':
                anomaly_weights = [0.2, 0.2, 0.3, 0.1, 0.2]
            else:
                anomaly_weights = [0.15, 0.25, 0.2, 0.2, 0.2]
            
            for sensor in building_sensors:
                if created >= target:
                    break
                    
                num_anomalies = random.randint(1, 3)
                for _ in range(num_anomalies):
                    if created >= target:
                        break
                    
                    anomaly_type, severity, value_type, threshold, detected = random.choices(
                        anomaly_types, weights=anomaly_weights
                    )[0]
                    
                    base_time = timezone.now() - timedelta(days=random.randint(1, 25))
                    timestamp = base_time + timedelta(hours=random.randint(0, 500))
                    
                    anomaly = Anomaly.objects.create(
                        sensor=sensor,
                        timestamp=timestamp,
                        anomaly_type=anomaly_type,
                        severity=severity,
                        value_detected=detected + random.uniform(-200, 200),
                        threshold_value=threshold,
                        description=f"Detected {anomaly_type.replace('_', ' ').lower()} in {sensor.location} at {sensor.building.name}",
                        is_resolved=random.choice([True, True, False])
                    )
                    
                    Alert.objects.create(
                        building=sensor.building,
                        anomaly=anomaly,
                        acknowledged=random.choice([True, True, False])
                    )
                    
                    created += 1
        
        self.stdout.write(f'Created {created} anomalies with alerts')
