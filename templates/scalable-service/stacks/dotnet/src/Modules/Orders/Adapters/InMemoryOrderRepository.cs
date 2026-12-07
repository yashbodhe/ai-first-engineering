using System.Collections.Generic;

namespace App.Modules.Orders.Adapters;

internal sealed class InMemoryOrderRepository : IOrderRepository
{
    private readonly Dictionary<string, Order> _orders = [];

    public void Save(Order order) => _orders[order.Id] = order;

    public Order? Get(string orderId) => _orders.GetValueOrDefault(orderId);
}
