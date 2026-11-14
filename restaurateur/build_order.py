from geopy.distance import distance


def can_cook(order, restaurant):
    needed_products = [item.product for item in order.items.all()]
    if not needed_products:
        return False

    menu_products = [mi.product for mi in restaurant.menu_items.all()]

    for product in needed_products:
        if product not in menu_products:
            return False
    return True


def build_order_item(
    order, all_restaurants, order_coords, restaurant_coords, addresses_error
):
    if order.restaurant:
        capable_restaurants = [order.restaurant]
        assigned_restaurant = order.restaurant
    else:
        capable_restaurants = [
            restaurant for restaurant in all_restaurants if can_cook(order, restaurant)
        ]
        assigned_restaurant = None

    client_coords = order_coords.get(order.address)
    restaurant_places = []

    if client_coords:
        client_lat, client_lon = client_coords

        for restaurant in all_restaurants:
            rest_coords = restaurant_coords.get(restaurant.address)
            if rest_coords:
                restaurant_lat, restaurant_lon = rest_coords
                count_distance = distance(
                    (client_lat, client_lon), (restaurant_lat, restaurant_lon)
                ).km
                restaurant_places.append(
                    {"restaurant": restaurant, "distance": round(count_distance, 1)}
                )
        restaurant_places.sort(key=lambda item: item["distance"])

    return {
        "id": order.id,
        "status": order.get_status_display(),
        "comments": order.comments,
        "total_price": order.total_price,
        "pay_order": order.get_pay_display(),
        "firstname": order.firstname,
        "lastname": order.lastname,
        "phonenumber": order.phonenumber,
        "address": order.address,
        "errors": addresses_error.get(order.address),
        "restaurant": restaurant_places,
        "capable_restaurants": capable_restaurants,
        "assigned_restaurant": assigned_restaurant,
        "registrated_at": order.registrated_at,
        "called_at": order.called_at,
        "delivered_at": order.delivered_at,
    }
