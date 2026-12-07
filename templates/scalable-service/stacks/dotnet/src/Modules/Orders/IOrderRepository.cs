namespace App.Modules.Orders;

public interface IOrderRepository
{
    void Save(Order order);

    Order? Get(string orderId);
}
