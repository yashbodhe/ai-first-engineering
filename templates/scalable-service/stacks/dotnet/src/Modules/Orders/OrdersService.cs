using System;
using System.Collections.Generic;
using App.Modules.Catalog;
using App.Modules.Orders.Domain;

namespace App.Modules.Orders;

public sealed class OrdersService(CatalogService catalog, IOrderRepository orders, Func<string> nextId)
{
    public Order PlaceOrder(IReadOnlyList<OrderLine> lines)
    {
        var priced = Pricing.PriceLines(lines, sku => catalog.GetProduct(sku).UnitPriceMinor);
        var order = new Order(nextId(), priced);
        orders.Save(order);
        return order;
    }

    public Order? GetOrder(string orderId) => orders.Get(orderId);
}
