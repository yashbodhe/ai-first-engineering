using System;
using App;
using App.Modules.Orders;

var orders = Composition.BuildOrders();
var order = orders.PlaceOrder([new OrderLine("TEA-001", 2), new OrderLine("MUG-002", 1)]);
Console.WriteLine($"{order.Id}: total {order.TotalMinor} minor units");
