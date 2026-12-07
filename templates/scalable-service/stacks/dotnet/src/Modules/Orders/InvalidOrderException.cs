using System;

namespace App.Modules.Orders;

public sealed class InvalidOrderException(string message) : Exception(message);
