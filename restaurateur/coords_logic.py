from places.models import Places
from star_burger.settings import yandex_geocoder

from .geocoder_logic import fetch_coordinates


def get_coords(all_restaurants, orders):
    restaurants_address = [rest.address for rest in all_restaurants]
    orders_address = [order.address for order in orders if order.address]

    order_coords = {}
    for place in Places.objects.filter(address__in=orders_address):
        order_coords[place.address] = (place.lat, place.lon)

    restaurant_coords = {}
    for place in Places.objects.filter(address__in=restaurants_address):
        restaurant_coords[place.address] = (place.lat, place.lon)

    new_order_coords = []
    addresses_error = {}
    for order in orders:
        if order.address not in order_coords:
            new_coords = fetch_coordinates(yandex_geocoder, order.address)
            if new_coords:
                lon, lat = float(new_coords[0]), float(new_coords[1])
                order_coords[order.address] = (lat, lon)
                new_order_coords.append(Places(address=order.address, lat=lat, lon=lon))
            else:
                addresses_error[order.address] = "Адрес не найден"
    Places.objects.bulk_create(new_order_coords)

    new_restaurant_coords = []
    for restaurant in all_restaurants:
        if restaurant.address not in restaurant_coords:
            new_coords = fetch_coordinates(yandex_geocoder, restaurant.address)
            if new_coords:
                lon, lat = float(new_coords[0]), float(new_coords[1])
                restaurant_coords[restaurant.address] = (lat, lon)
                new_restaurant_coords.append(
                    Places(address=restaurant.address, lat=lat, lon=lon)
                )
    Places.objects.bulk_create(new_restaurant_coords)

    return order_coords, restaurant_coords, addresses_error
